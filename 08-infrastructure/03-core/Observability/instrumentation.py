import functools
import time

from opentelemetry import metrics, trace
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.semconv.resource import ResourceAttributes

# Global Telemetry State
_is_initialized = False
_tracer = None
_meter = None

def setup_telemetry(service_name: str, endpoint: str = "http://localhost:4317"):
    """
    Initialize OpenTelemetry Tracing and Metrics.
    """
    global _is_initialized, _tracer, _meter

    if _is_initialized:
        return

    resource = Resource.create({
        ResourceAttributes.SERVICE_NAME: service_name,
    })

    # Setup Tracing
    trace_provider = TracerProvider(resource=resource)
    otlp_trace_exporter = OTLPSpanExporter(endpoint=endpoint, insecure=True)
    trace_provider.add_span_processor(BatchSpanProcessor(otlp_trace_exporter))
    trace.set_tracer_provider(trace_provider)
    _tracer = trace.get_tracer(__name__)

    # Setup Metrics
    otlp_metric_exporter = OTLPMetricExporter(endpoint=endpoint, insecure=True)
    metric_reader = PeriodicExportingMetricReader(otlp_metric_exporter)
    meter_provider = MeterProvider(resource=resource, metric_readers=[metric_reader])
    metrics.set_meter_provider(meter_provider)
    _meter = metrics.get_meter(__name__)

    _is_initialized = True
    print(f"Telemetry initialized for service: {service_name}")

def get_tracer():
    if not _is_initialized:
        setup_telemetry("sharedbrain-default")
    return _tracer

def get_meter():
    if not _is_initialized:
        setup_telemetry("sharedbrain-default")
    return _meter

# --- Decorators for Instrumentation ---

def instrument_llm_call(model_name: str):
    """
    Decorator to instrument LLM calls (e.g., to OpenAI, Anthropic).
    Tracks duration, token usage (if available in return), and errors.
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            tracer = get_tracer()
            meter = get_meter()

            # Metrics
            latency_histogram = meter.create_histogram(
                name="llm.request.duration",
                description="Duration of LLM requests",
                unit="ms"
            )
            request_counter = meter.create_counter(
                name="llm.requests.total",
                description="Total number of LLM requests"
            )

            start_time = time.time()
            request_counter.add(1, {"model": model_name})

            with tracer.start_as_current_span(f"llm_call_{model_name}") as span:
                span.set_attribute("llm.system", "SharedBrain")
                span.set_attribute("llm.model", model_name)

                try:
                    result = func(*args, **kwargs)
                    span.set_status(trace.Status(trace.StatusCode.OK))

                    # Try to extract token usage if result is a dict-like object
                    if isinstance(result, dict) and "usage" in result:
                        span.set_attribute("llm.usage.total_tokens", result["usage"].get("total_tokens", 0))

                    return result
                except Exception as e:
                    span.set_status(trace.Status(trace.StatusCode.ERROR))
                    span.record_exception(e)
                    request_counter.add(1, {"model": model_name, "status": "error"})
                    raise
                finally:
                    duration_ms = (time.time() - start_time) * 1000
                    latency_histogram.record(duration_ms, {"model": model_name})
        return wrapper
    return decorator

def instrument_rag_query(knowledge_base: str):
    """
    Decorator to instrument RAG retrieval queries.
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            tracer = get_tracer()
            meter = get_meter()

            request_counter = meter.create_counter(
                name="rag.query.total",
                description="Total number of RAG queries"
            )

            request_counter.add(1, {"kb": knowledge_base})

            with tracer.start_as_current_span(f"rag_query_{knowledge_base}") as span:
                span.set_attribute("rag.kb", knowledge_base)
                # Assume the first arg is the query if present
                if args:
                    span.set_attribute("rag.query_text_preview", str(args[0])[:50])

                try:
                    result = func(*args, **kwargs)
                    span.set_status(trace.Status(trace.StatusCode.OK))
                    # If result is a list of docs, track count
                    if isinstance(result, list):
                        span.set_attribute("rag.retrieved_count", len(result))
                    return result
                except Exception as e:
                    span.set_status(trace.Status(trace.StatusCode.ERROR))
                    span.record_exception(e)
                    raise
        return wrapper
    return decorator

def instrument_agent_action(agent_name: str, action_type: str):
    """
    Decorator to instrument Agent actions.
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            tracer = get_tracer()

            with tracer.start_as_current_span(f"agent_action_{agent_name}_{action_type}") as span:
                span.set_attribute("agent.name", agent_name)
                span.set_attribute("agent.action", action_type)

                try:
                    result = func(*args, **kwargs)
                    span.set_status(trace.Status(trace.StatusCode.OK))
                    return result
                except Exception as e:
                    span.set_status(trace.Status(trace.StatusCode.ERROR))
                    span.record_exception(e)
                    raise
        return wrapper
    return decorator
