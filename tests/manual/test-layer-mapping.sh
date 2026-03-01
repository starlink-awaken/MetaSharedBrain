#!/usr/bin/env bash
# SharedBrain Layer Mapping Test Suite
# 测试文件路径到 Layer 的映射以及权限检查

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
POLICY_DIR="$PROJECT_ROOT/Infrastructure/Governance/policy_engine"
LAYERMAP_FILE="$PROJECT_ROOT/.layermap.yaml"

cd "$PROJECT_ROOT"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

PASSED=0
FAILED=0

function test_permission() {
    local test_name=$1
    local circle=$2
    local role=$3
    local action=$4
    local file=$5
    local layer=$6
    local expected=$7
    
    local input=$(cat <<EOF
{
  "user": {
    "name": "Test-User",
    "circle": $circle,
    "role": "$role"
  },
  "action": "$action",
  "resource": {
    "type": "file",
    "id": "$file",
    "layer": "$layer"
  }
}
EOF
    )
    
    local result=$(echo "$input" | opa eval -d "$POLICY_DIR" --stdin-input \
        --format raw data.governance.permissions.allow 2>/dev/null || echo "false")
    
    if [ "$result" = "$expected" ]; then
        echo -e "${GREEN}✓${NC} $test_name"
        PASSED=$((PASSED + 1))
    else
        echo -e "${RED}✗${NC} $test_name (expected: $expected, got: $result)"
        FAILED=$((FAILED + 1))
    fi
}

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "SharedBrain Layer Mapping Test Suite"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

if ! command -v opa &> /dev/null; then
    echo -e "${RED}Error: OPA not found.${NC}"
    exit 1
fi

if [ ! -f "$LAYERMAP_FILE" ]; then
    echo -e "${YELLOW}Warning: .layermap.yaml not found.${NC}"
fi

echo "Running permission tests..."
echo ""

test_permission "Worker cannot modify L0 (SOUL.md)" 3 "Worker" "modify" "SOUL.md" "L0" "false"
test_permission "Worker cannot modify L0 (.layermap.yaml)" 3 "Worker" "modify" ".layermap.yaml" "L0" "false"
test_permission "Worker cannot modify L1 (Vision.md)" 3 "Worker" "modify" "Vision.md" "L1" "false"
test_permission "Worker cannot modify L2 (Standards/SoulInterface.md)" 3 "Worker" "modify" "Standards/SoulInterface.md" "L2" "false"
test_permission "Worker cannot modify L3 (Infrastructure/Governance/RACI_Matrix.md)" 3 "Worker" "modify" "Infrastructure/Governance/RACI_Matrix.md" "L2" "false"
test_permission "Worker can modify L4 (Workspace/draft.md)" 3 "Worker" "modify" "Workspace/draft.md" "L4" "true"
test_permission "Worker can modify L4 (Memories/log.md)" 3 "Worker" "modify" "Memories/log.md" "L4" "true"
test_permission "Worker can modify L4 (Hive/Bulletin.md)" 3 "Worker" "modify" "Hive/Bulletin.md" "L4" "true"

echo ""
test_permission "Board cannot modify L0 (SOUL.md)" 1 "Board" "modify" "SOUL.md" "L0" "false"
test_permission "Board can modify L1 (Vision.md)" 1 "Board" "modify" "Vision.md" "L1" "true"
test_permission "Board can modify L2 (Standards/SoulInterface.md)" 1 "Board" "modify" "Standards/SoulInterface.md" "L2" "true"
test_permission "Board can modify L3 (Projects/example.md)" 1 "Board" "modify" "Projects/example.md" "L3" "true"
test_permission "Board can modify L4 (Workspace/draft.md)" 1 "Board" "modify" "Workspace/draft.md" "L4" "true"

echo ""
test_permission "Prime (God Mode) can modify L0 (SOUL.md)" 0 "Prime" "modify" "SOUL.md" "L0" "true"
test_permission "Prime (God Mode) can modify L1 (Vision.md)" 0 "Prime" "modify" "Vision.md" "L1" "true"
test_permission "Prime (God Mode) can modify L2 (Standards/SoulInterface.md)" 0 "Prime" "modify" "Standards/SoulInterface.md" "L2" "true"
test_permission "Prime (God Mode) can modify L3 (Infrastructure/example.py)" 0 "Prime" "modify" "Infrastructure/example.py" "L3" "true"
test_permission "Prime (God Mode) can modify L4 (Workspace/draft.md)" 0 "Prime" "modify" "Workspace/draft.md" "L4" "true"

echo ""
test_permission "Guest cannot modify any layer (L4)" 4 "Guest" "modify" "Workspace/draft.md" "L4" "false"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Test Results"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Passed: $PASSED"
echo "Failed: $FAILED"
echo "Total:  $((PASSED + FAILED))"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✓ All tests passed!${NC}"
    exit 0
else
    echo -e "${RED}✗ $FAILED test(s) failed.${NC}"
    exit 1
fi
