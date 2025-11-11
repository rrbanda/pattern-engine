"""Pattern Learner Agent - Autonomous pattern discovery."""

import json
from datetime import datetime
from typing import Dict, List

from langgraph.prebuilt import create_react_agent
from langchain_core.messages import SystemMessage

from ...models.pattern import PatternCondition, PaymentPattern
from ...models.state import GraphState
from ...storage.neo4j_pattern_store import Neo4jPatternStore
from ...utils.config import get_config, get_learner_llm
from ...utils.logger import get_logger
from .tools import (
    # Graph-based tools (Pure Neo4j mode)
    discover_error_resolution_patterns_tool,
    find_similar_historical_cases_tool,
    analyze_operator_expertise_tool,
    get_graph_statistics_tool,
    # Policy/criteria tools
    get_learning_criteria_tool,
    validate_pattern_quality_tool,
)

logger = get_logger(__name__)


def pattern_learner_node(state: GraphState) -> Dict:
    """Pattern Learner node - discovers patterns from Neo4j graph database.
    
    Pure Neo4j mode - queries graph directly, no CSV dependency.
    Returns updated state dictionary with next_node for routing.
    """
    logger.info("🔍 Pattern Learner Agent Starting (Pure Neo4j Mode)...")
    config = get_config()
    
    logger.info("  Querying Neo4j graph database for pattern discovery...")
    
    # Create ReAct agent with Pure Neo4j tools (using system prompt from config)
    llm = get_learner_llm()
    tools = [
        # Graph-based discovery tools (Neo4j)
        get_graph_statistics_tool,          # Get overall graph stats (start here)
        discover_error_resolution_patterns_tool,  # Find error → action patterns
        find_similar_historical_cases_tool,  # Find similar successful resolutions
        analyze_operator_expertise_tool,     # Analyze operator success rates
        # Policy/criteria tools
        get_learning_criteria_tool,        # Query quality criteria dynamically
        validate_pattern_quality_tool,      # Validate pattern quality
    ]
    
    # Get system prompt from config
    system_prompt = config.agent_prompts.pattern_learner
    agent = create_react_agent(llm, tools)
    
    # Prepare context for agent with system prompt (Pure Neo4j mode)
    agent_input = {
        "messages": [
            SystemMessage(content=system_prompt),
            {
                "role": "user",
                "content": f"""Discover automation patterns from the Neo4j payment graph database.

Your Mission:
- Query the graph database to discover reliable error resolution patterns
- Analyze graph relationships: payments → errors → actions → operators
- Leverage contextual relationships (countries, payment types, operator expertise)

Requirements:
- Minimum support: {config.pattern_learning.min_support} cases
- Minimum success rate: {config.pattern_learning.min_success_rate:.0%}

Your Approach:
1. Start with get_graph_statistics_tool to understand the data landscape
2. Use discover_error_resolution_patterns_tool to find error → action patterns
3. Validate patterns using validate_pattern_quality_tool
4. Optionally analyze operator expertise and similar cases for context

The graph database contains rich relational data that reveals patterns invisible in flat files.
Use your tools strategically to discover high-confidence, high-value automation patterns."""
            }
        ]
    }
    
    # Invoke ReAct agent
    logger.info("  Invoking ReAct agent with pattern discovery tools...")
    result = agent.invoke(agent_input)
    
    # Extract patterns from agent's tool calls and reasoning
    patterns = _extract_patterns_from_result(result, state)
    
    # Save patterns to Neo4j graph
    if patterns:
        pattern_store = Neo4jPatternStore()
        pattern_store.save_patterns(patterns)
        logger.info(f"  ✓ Learned and saved {len(patterns)} patterns to Neo4j")
    
    # Determine next node
    if state.mode == "learn":
        # Learning mode ends after pattern discovery
        next_node = "END"
        logger.info("  → Learning complete, ending workflow")
    else:
        # Processing mode continues to pattern matching
        next_node = "pattern_matcher"
        logger.info("  → Proceeding to pattern matcher")
    
    # Return state updates (don't include agent messages as they're LangChain objects)
    return {
        "learned_patterns": patterns,
        "patterns_discovered": len(patterns),
        "current_step": "pattern_learner_complete",
        "next_node": next_node,
    }


def _extract_patterns_from_result(result: Dict, state: GraphState) -> List[PaymentPattern]:
    """Extract patterns from agent result (Pure Neo4j mode).
    
    Extracts patterns discovered by the agent using graph tools.
    Falls back to directly calling discover_error_resolution_patterns_tool if needed.
    """
    patterns = []
    config = get_config()
    learning_config = config.pattern_learning
    
    # Try to extract patterns from agent's tool calls
    # Look for discover_error_resolution_patterns_tool calls in the result
    discovered_patterns = None
    
    if "messages" in result:
        for msg in result["messages"]:
            if isinstance(msg, dict) and msg.get("type") == "tool":
                if msg.get("name") == "discover_error_resolution_patterns_tool":
                    # Found the tool call, extract content
                    if "content" in msg:
                        try:
                            content = json.loads(msg["content"]) if isinstance(msg["content"], str) else msg["content"]
                            if "patterns" in content:
                                discovered_patterns = content["patterns"]
                                break
                        except:
                            pass
    
    # Fallback: Directly call the graph tool if agent didn't use it properly
    if not discovered_patterns:
        logger.info("  Fallback: Directly querying graph for patterns...")
        tool_result = discover_error_resolution_patterns_tool.invoke({
            "min_support": learning_config.min_support
        })
        discovered_patterns = tool_result.get("patterns", [])
    
    # Convert graph patterns to PaymentPattern objects
    pattern_id = 1
    for graph_pattern in discovered_patterns:
        error_code = graph_pattern.get("error_code")
        error_message = graph_pattern.get("error_message", "")
        action_type = graph_pattern.get("action_type")
        support_count = graph_pattern.get("support_count", 0)
        success_rate = graph_pattern.get("success_rate", 1.0)
        example_payments = graph_pattern.get("example_payments", [])
        
        # Skip if error_code or action_type is missing
        if not error_code or not action_type:
            logger.warning(f"  Skipping pattern with missing error_code or action_type")
            continue
        
        # Build pattern name and description
        pattern_name = f"{error_code.replace('ERR_', '').replace('_', ' ').title()} - {action_type}"
        description = f"Automatically {action_type.lower()} payments with {error_code}: {error_message}"
        
        # Create pattern conditions
        conditions = [
            PatternCondition(
                field="error_code",
                operator="equals",
                value=error_code,
                description=f"Payment has error code {error_code}"
            )
        ]
        
        # Create pattern object
        pattern = PaymentPattern(
            pattern_id=f"PAT-{pattern_id:03d}",
            pattern_name=pattern_name,
            description=description,
            conditions=conditions,
            recommended_action=action_type,
            action_details={
                "action_type": action_type,
                "error_code": error_code,
                "source": "neo4j_graph"
            },
            confidence_score=min(success_rate + learning_config.confidence_boost, 1.0),
            support_count=support_count,
            success_rate=success_rate,
            example_payment_ids=example_payments[:5],
            reasoning=f"Pattern discovered from Neo4j graph: {support_count} successful cases with {success_rate:.1%} success rate",
            created_at=datetime.now(),
        )
        
        patterns.append(pattern)
        pattern_id += 1
        
        logger.info(f"  ✓ Learned pattern: {pattern.pattern_name} (support={support_count}, confidence={pattern.confidence_score:.2f})")
    
    return patterns
