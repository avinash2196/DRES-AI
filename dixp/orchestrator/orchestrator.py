"""
Orchestrator Logic

Coordinates agent execution using a simple sequential approach.
In production, could use LangGraph or similar.
"""

from agents.intent_classification_agent import IntentClassificationAgent
from agents.data_planning_agent import DataPlanningAgent
from agents.evaluation_retrieval_agent import EvaluationRetrievalAgent
from agents.database_verification_agent import DatabaseVerificationAgent
from agents.trace_analysis_agent import TraceAnalysisAgent
from agents.explainability_agent import ExplainabilityAgent
from agents.educator_agent import EducatorAgent
from tools.mcp_client import MCPClient, MCPDRESClient, MCPDatabaseClient
import logging

class Orchestrator:
    def __init__(self, debug: bool = False):
        self.debug = debug
        self.logger = logging.getLogger(self.__class__.__name__)
        
        if debug:
            logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            self.logger.setLevel(logging.DEBUG)
        else:
            self.logger.setLevel(logging.INFO)
        
        # Initialize MCP clients (optional for testing)
        try:
            dres_mcp_client = MCPClient("http://localhost:3001")
            db_mcp_client = MCPClient("http://localhost:3002")
            self.dres_client = MCPDRESClient(dres_mcp_client)
            self.db_client = MCPDatabaseClient(db_mcp_client)
            self.logger.info("MCP clients initialized successfully")
        except Exception as e:
            self.logger.warning(f"MCP clients not available: {e}. Some agents may not work.")
            self.dres_client = None
            self.db_client = None
        
        self.agents = {
            "intent_classification": IntentClassificationAgent(debug=debug),
            "data_planning": DataPlanningAgent(debug=debug),
            "evaluation_retrieval": EvaluationRetrievalAgent(self.dres_client) if self.dres_client else None,
            "database_verification": DatabaseVerificationAgent(self.db_client) if self.db_client else None,
            "trace_analysis": TraceAnalysisAgent(debug=debug),
            "explainability": ExplainabilityAgent(debug=debug),
            "educator": EducatorAgent(debug=debug)
        }
        
        self.execution_order = [
            "intent_classification",
            "data_planning",
            "evaluation_retrieval",
            "database_verification",
            "trace_analysis",
            "explainability"
        ]

    def process_query(self, user_query: str, conversation_id: str = None, conversation_history: list = None) -> str:
        self.logger.info(f"Starting query processing: {user_query}")
        context = {"user_query": user_query}

        # Add conversation context if available
        if conversation_id:
            context["conversation_id"] = conversation_id
        if conversation_history:
            context["conversation_history"] = conversation_history

        # Always run intent classification and data planning first
        for agent_name in ["intent_classification", "data_planning"]:
            self.logger.info(f"Executing agent: {agent_name}")
            agent = self.agents[agent_name]
            context = agent.process(context)
            if "error" in context:
                self.logger.error(f"Error in {agent_name}: {context['error']}")
                return context["error"]

        # Check if this is an educational query
        intent = context.get("intent_classification", {}).get("intent", "")
        if intent == "educational":
            # For educational queries, only run the educator agent
            self.logger.info("Educational query detected - using educator agent")
            agent = self.agents["educator"]
            context = agent.process(context)
            if "error" in context:
                self.logger.error(f"Error in educator: {context['error']}")
                return context["error"]

            if "educational_response" not in context:
                self.logger.error("No educational response generated")
                return "Error: No educational response generated"

            # Return educational response directly
            educational_data = context["educational_response"]
            self.logger.info(f"Educational query processing completed successfully")
            return educational_data
        else:
            # Get the data plan to determine which agents to run
            data_plan = context.get("data_plan", {})
            needs_evaluation = "evaluate_record" in data_plan.get("api_calls", [])
            needs_debug_notes = data_plan.get("needs_debug_notes", False)

            # Conditionally run remaining agents based on data plan
            conditional_agents = []

            if needs_evaluation and self.agents.get("evaluation_retrieval"):
                conditional_agents.append("evaluation_retrieval")

            if self.agents.get("database_verification"):
                conditional_agents.append("database_verification")  # Always run for data verification

            if needs_debug_notes and needs_evaluation and self.agents.get("trace_analysis"):
                conditional_agents.append("trace_analysis")

            if self.agents.get("explainability"):
                conditional_agents.append("explainability")  # Always run last

            for agent_name in conditional_agents:
                self.logger.info(f"Executing agent: {agent_name}")
                agent = self.agents[agent_name]
                context = agent.process(context)
                if "error" in context:
                    self.logger.error(f"Error in {agent_name}: {context['error']}")
                    return context["error"]

            if "final_explanation" not in context:
                self.logger.error("No final explanation generated")
                return "Error: No explanation generated"

            explanation = context["final_explanation"]
            self.logger.info(f"Query processing completed successfully")
            return explanation

# Example usage
if __name__ == "__main__":
    orchestrator = Orchestrator()
    result = orchestrator.process_query("Why was record 123 rejected?")
    print(result)