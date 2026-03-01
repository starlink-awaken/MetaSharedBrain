---
owner: '@Worker-Antigravity'
status: DRAFT
created: '2026-02-19'
integration_target: SharedBrain Sensor/Actuator Network
genomic_role: ACTUATOR
repository: hummingbot/hummingbot
version: master
Status: DRAFT
Version: 1.0
Owner: TBD
Created: 2026-02-20
Layer: L3
Type: Documentation
Authority: 06-context/INDEX.md
---


# hummingbot: Automated Trading Actuator

## L0: Formal Logic (Type & Contract Definitions)

### Core Abstraction
```
TradingEngine ≝ {
  portfolio: Assets,
  strategies: Strategy[],
  exchange_connectors: ExchangeConnector[],
  order_pipeline: OrderQueue,
  risk_limits: RiskProfile,
  state: IDLE | RUNNING | PAUSED | ERROR
}

ExchangeConnector ≝ {
  exchange_type: CLOB_CEX | CLOB_DEX | AMM_DEX | ROUTER,
  name: string,
  auth_credentials: Credentials,
  rate_limit: RateLimit,
  order_types: OrderType[],
  settlement_time: Duration,
  min_notional: Amount
}

Strategy ≝ {
  name: string,
  parameters: StrategyParams,
  assets: TradingPair[],
  decision_interval: Duration,
  signal_source: PriceOracle | BehavioralSignal,
  execution_policy: ExecutionPolicy
}

Order ≝ {
  strategy_id: UUID,
  exchange_id: string,
  trading_pair: TradingPair,
  side: BUY | SELL,
  order_type: LIMIT | MARKET | STOP,
  quantity: Amount,
  price: Optional[Price],
  time_in_force: GTC | IOC | FOK,
  risk_score: RiskScore,
  status: PENDING | SUBMITTED | FILLED | PARTIAL | CANCELLED | ERROR
}

RiskProfile ≝ {
  max_position_size: Amount,
  max_daily_loss: Amount,
  max_slippage_pct: Percentage,
  max_leverage: Multiplier,
  stop_loss_trigger: Price | Percentage,
  circuit_breaker: TriggerCondition
}
```

### State Machine
```
IDLE -> RUNNING: start(strategies)
RUNNING -> PAUSED: pause()
RUNNING -> ERROR: circuit_breaker_triggered()
PAUSED -> RUNNING: resume()
RUNNING -> IDLE: stop()
ERROR -> IDLE: reset()
```

### Guarantees
- **Atomicity**: Each order is atomic on target exchange; no partial submissions
- **Risk Compliance**: No order submitted if would violate RiskProfile
- **Finality**: Orders settled via exchange settlement mechanics (CLOB fill, AMM swap)
- **Auditability**: All orders logged with execution timestamp and fill price

---

## L1: Interface (API Contracts & Methods)

### Primary Trading Interface
```python
class HummingbotEngine:
  def __init__(self,
    exchange_connectors: Dict[str, ExchangeConnector],
    risk_profile: RiskProfile,
    logger: AuditLogger
  ) -> HummingbotEngine
  
  async def load_strategy(
    strategy_file: str,
    parameters: Dict[str, Any]
  ) -> Strategy
    Preconditions:
      - strategy_file exists and is valid YAML/JSON
      - parameters satisfy strategy constraints
    Postconditions:
      - strategy registered and ready to execute
    Throws:
      - FileNotFoundError: strategy file missing
      - ValidationError: invalid parameters
  
  async def start(
    strategy_id: UUID,
    initial_balance: Amount,
    max_runtime: Optional[Duration] = None
  ) -> ExecutionHandle
    Preconditions:
      - strategy_id registered
      - initial_balance >= min_position
      - risk_profile validates initial_balance
    Postconditions:
      - trading loop begins
      - orders flow to exchange_connectors
    Throws:
      - RiskViolation: initial_balance exceeds limits
  
  async def submit_order(
    order: Order
  ) -> OrderReceipt
    Preconditions:
      - order validates against risk_profile
      - exchange_connector available
      - sufficient balance/margin
    Postconditions:
      - order queued for exchange submission
      - audit log created
    Throws:
      - RiskViolation: exceeds position limits
      - ExchangeError: connector responds with error
  
  async def get_portfolio_state() -> Portfolio
    Returns: current holdings, P&L, margin usage
  
  def set_risk_limits(limits: RiskProfile) -> None
    Preconditions:
      - limits.max_daily_loss > current losses
    Postconditions:
      - new limits enforced for all future orders
```

### Supported Exchange Types

**CLOB CEX** (Centralized Order Books):
```
- Binance, Coinbase, Kraken, FTX (archived)
- REST/WebSocket API
- Order types: LIMIT, MARKET, STOP_LOSS, TAKE_PROFIT
- Settlement: Near-instant (< 1 sec)
```

**CLOB DEX** (Decentralized Order Books):
```
- dYdX, 0x, CowSwap
- Smart contract interaction
- Order types: LIMIT (via relayer), MARKET (via liquidity pool)
- Settlement: On-chain (10-30 sec per blockchain)
```

**AMM DEX** (Automated Market Makers):
```
- Uniswap, SushiSwap, Curve
- Algorithmic pricing: price = reserves ratio
- Order type: SWAP (implicit market order)
- Settlement: Atomic within single transaction
```

**Router**:
```
- MEV protection (e.g., Flashbots Protect)
- Splits orders across DEX liquidity pools
- Optimizes execution price via pathfinding
```

### Output Contract
```json
{
  "execution_session": {
    "strategy": "avellaneda_market_making",
    "exchange": "binance",
    "start_time": "2026-02-19T10:00:00Z",
    "end_time": "2026-02-19T14:30:00Z",
    "duration_sec": 16200
  },
  "portfolio": {
    "starting_balance": 10000.00,
    "ending_balance": 10324.67,
    "total_pnl": 324.67,
    "pnl_percentage": 3.25
  },
  "orders": {
    "total_submitted": 1247,
    "filled": 1198,
    "partial": 31,
    "cancelled": 18,
    "failed": 0,
    "average_execution_time_ms": 542
  },
  "risk_metrics": {
    "max_drawdown_pct": 2.1,
    "sharpe_ratio": 1.87,
    "win_rate": 0.623,
    "avg_trade_duration_sec": 287
  }
}
```

---

## L2: Narrative (Integration Stories & Workflows)

### Actuator Role in SharedBrain

**Purpose**: Execution layer for portfolio optimization and market-reactive trading. Transforms algorithmic decisions into live market positions.

**Data Flow**:
```
Input (market state + strategy signal)
  ↓
[DECISION ENGINE] cortex.compute_trading_signal(market_data)
  ↓
Signal: {pair: "BTC/USDT", side: "BUY", urgency: HIGH}
  ↓
[ACTUATOR] hummingbot.submit_order(Signal)
  ├─→ Risk validation (portfolio checks)
  ├─→ Exchange selection (best liquidity)
  ├─→ Order construction (price, quantity, timing)
  ├─→ Submission via ExchangeConnector
  ↓
Execution feedback
  ↓
Output (filled quantity, execution price, latency)
  ↓
[FEEDBACK LOOP] cortex.process_fill(execution_data)
           └─→ update strategy parameters
```

### Integration Story: Liquidation Prevention

**Scenario**: SharedBrain monitors a leveraged position. Spot price hits liquidation threshold.

**Workflow**:
1. **Alert triggered**: `position_health = 1.05x` (liquidation at 1.0x)
2. **Cortex decision**: 
   ```python
   await cortex.risk_analyzer.liquidation_check()
   # Result: CRITICAL - margin call imminent
   # Decision: REDUCE_POSITION
   signal = Signal(
     pair="ETH/USDT",
     side="SELL",
     quantity=10.0,  # exit position
     urgency="IMMEDIATE",
     stop_loss=0  # market order
   )
   ```
3. **Hummingbot execution**:
   ```python
   await hummingbot.submit_order(
     Order(
       trading_pair="ETH/USDT",
       side="SELL",
       quantity=10.0,
       order_type="MARKET",  # fastest execution
       exchange_id="binance",  # best liquidity
       risk_override="liquidation_prevention"
     )
   )
   ```
4. **Result**: Position exited in ~500ms, loss contained.
5. **Audit**: Event logged with causal chain for post-mortem analysis.

### Integration Story: Multi-Strategy Arbitrage

**Scenario**: SharedBrain detects price discrepancy between CEX and DEX for same token pair.

**Workflow**:
1. **Sensor input** (free-llm-api-resources adapted for price feeds):
   ```
   CEX (Binance): BTC/USDT = $45,320
   DEX (Uniswap):  BTC/USDT = $45,250 (+ 0.70 slippage)
   
   Effective DEX price = $45,180
   Spread = $140 per BTC
   Profitable? Yes (after gas costs ~$50)
   Expected profit/transaction: $90 per BTC
   ```

2. **Cortex strategy dispatch**:
   ```python
   await hummingbot.start_strategy(
     strategy={
       "name": "cex_dex_arbitrage",
       "exchanges": ["binance", "uniswap"],
       "parameters": {
         "amount_btc": 1.0,
         "min_profit_pct": 0.15,
         "execution_timeout_sec": 60,
         "bridge_currency": "USDT"  # on CEX
       }
     }
   )
   ```

3. **Atomic execution**:
   ```
   T0: BUY 1 BTC on Binance @ $45,320 (spend $45,320 USDT)
   T1: TRANSFER 1 BTC to Uniswap wallet (~30 sec)
   T2: SWAP 1 BTC for ~$45,180 USDT on Uniswap (~10 sec)
   T3: Net gain = $45,180 - $45,320 + slippage/fees = loss! ABORT
   
   OR (if profitable):
   T3: Net gain = $45,500 - $45,320 - $100 gas = $80 profit
   T4: Logged and balanced updated
   ```

4. **Cycle time**: ~45 seconds per iteration. Multi-day cumulative returns.

### Integration Story: Market Making with Volatility Adaptation

**Scenario**: AstrBot user asks: "Should I market-make BTC/USDT right now?"

**Workflow**:
1. **User query routed to cortex** (via AstrBot):
   ```
   "Should I market-make BTC/USDT right now?"
   ```

2. **Cortex fetches live market data**:
   ```python
   volatility = await free_llm_resources.get_volatility_model(
     pair="BTC/USDT",
     lookback="1h"
   )
   # Result: volatility_pct = 2.3% (elevated)
   
   spreads = await hummingbot.get_exchange_spreads("BTC/USDT")
   # Result: {binance: 0.05%, kraken: 0.08%, dydx: 0.12%}
   
   edge_analysis = await cortex.compute_market_making_edge(
     volatility=volatility,
     spreads=spreads,
     inventory_level=0.5
   )
   # Result: edge_bps = 2.1 bps (positive but tight)
   ```

3. **Recommendation generated**:
   ```
   "Market conditions marginal for MM. Volatility elevated (2.3%).
    Spreads compressed to 5bps on Binance.
    Estimated edge: 2.1bps per round-trip.
    
    RECOMMENDATION: Begin with half position (5 BTC inventory instead of 10).
    Adjust dynamically if volatility drops.
    
    Profit target: $200/day. Stop loss: $50/day."
   ```

4. **User confirms**, cortex auto-executes:
   ```python
   await hummingbot.start(
     strategy="avellaneda_market_making",
     parameters={
       "pair": "BTC/USDT",
       "inventory_target": 5.0,
       "volatility_override": 0.023,
       "spread_pct": 0.15,  # 15bps half-spread
       "profit_target": 200,
       "stop_loss": 50
     }
   )
   ```

### Deployment Pattern: Multi-Strategy Fund

**Architecture**:
```
SharedBrain Cortex (Decision Engine)
  │
  ├─→ [Strategy 1] Market Making (passive)
  ├─→ [Strategy 2] Arbitrage (event-driven)
  ├─→ [Strategy 3] Trend Following (tail wind)
  │
  └─→ [ACTUATOR] hummingbot
       ├─→ ExchangeConnector (Binance, Kraken)
       ├─→ ExchangeConnector (Uniswap, Curve)
       └─→ ExchangeConnector (dYdX, CowSwap)
```

**Pseudo-code**:
```python
# In cortex.py
async def multi_strategy_fund_loop():
  await hummingbot.init_exchanges([
    ExchangeConnector("binance", credentials),
    ExchangeConnector("uniswap", credentials),
    ExchangeConnector("dydx", credentials)
  ])
  
  tasks = [
    hummingbot.start_strategy("market_making", {"pair": "BTC/USDT"}),
    hummingbot.start_strategy("arbitrage", {"pairs": ["ETH/USDC", "DAI/USDC"]}),
    hummingbot.start_strategy("trend_following", {"assets": all_tradable})
  ]
  
  while True:
    results = await asyncio.gather(*tasks)
    
    # Risk check across all strategies
    total_pnl = sum([r.pnl for r in results])
    total_drawdown = max([r.drawdown for r in results])
    
    if total_drawdown > daily_limit:
      await hummingbot.pause_all()
      await cortex.alert_users(f"Daily loss limit hit: ${total_drawdown}")
    
    # Log metrics to knowledge graph
    await knowledge_graph.ingest({
      "strategies_active": len(tasks),
      "total_pnl": total_pnl,
      "timestamp": now()
    })
    
    await asyncio.sleep(60)  # recalc every minute
```

### Performance & Scalability

**Throughput**:
- **Orders/second**: 100+ (limited by exchange API rate limits)
- **Latency**: 10-500ms (CEX), 10-30 sec (DEX, on-chain)
- **Strategies**: 100+ concurrent strategies per engine
- **Exchanges**: 50+ connectors available

**Resource Constraints**:
- Memory: ~200MB per 1000 active orders
- Network: 1-10 Mbps per exchange connection
- CPU: Minimal (mostly I/O wait for order fills)

**Failure Modes**:
- Exchange downtime → fallback to alternative liquidity
- Order rejection → retry or escalate to manual intervention
- Network latency → adaptive timing strategies

---

## L3: SharedBrain Integration Touchpoints

| Component | Interaction | Data Flow |
|-----------|------------|-----------|
| **Cortex** | Receives trading signals | Signal → Order |
| **free-llm-api-resources** | Volatility models & price feeds | Market data → Parameters |
| **AstrBot** | User intent translation | "Buy BTC" → hummingbot.submit_order() |
| **Knowledge Graph** | Trade execution logging | Order → Node |
| **RAG-Anything** | Post-trade analysis (chart generation) | Fill data → Visual |

---

## Configuration & Deployment

**Docker Compose**:
```yaml
hummingbot:
  image: hummingbot/hummingbot:latest
  environment:
    STRATEGY: "market_making"
    EXCHANGE: "binance"
    TRADING_PAIR: "BTC/USDT"
    LOG_LEVEL: "INFO"
  volumes:
    - ./strategies:/home/hummingbot/strategies
    - ./logs:/home/hummingbot/logs
  expose:
    - 8080
```

**SharedBrain Activation**:
```yaml
actuators:
  - name: hummingbot
    image: hummingbot/hummingbot:latest
    role: trading-execution
    resources:
      max_balance: 100000  # USD
      max_leverage: 2x
    triggers:
      - cortex.trading_signal_emitted
      - risk_manager.position_rebalance_required
```

---

## Genomic Contribution

**Organ Type**: Motor actuator (musculoskeletal system)

**Biological Analogy**: Like muscle fibers responding to motor neuron signals, hummingbot executes cortex trading decisions on live markets, converting abstract strategies into tangible profit/loss outcomes.

**Frequency**: Continuous (100+ orders/second during active trading)

**Signal Strength**: Actual market impact; orders directly affect portfolio value.
