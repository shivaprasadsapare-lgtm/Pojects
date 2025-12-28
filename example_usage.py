"""
Example Usage of SolidWorks AI Automation with Multi-Provider LLM Support

This script demonstrates how to use the SolidWorks agent with different
LLM providers (OpenAI, Gemini, or OpenRouter).

The provider is configured via the .env file:
  - LLM_PROVIDER: "gemini", "openai", or "openrouter"
  - LLM_MODEL_ID: Model identifier for the selected provider
"""

from src.agents.solidworks_agent import create_agent
from src.config.llm_config import get_llm_config


def print_config_info():
    """Print the current LLM configuration."""
    print("\n" + "=" * 70)
    print("SolidWorks AI Automation - Example Usage")
    print("=" * 70)

    try:
        config = get_llm_config()
        print(f"\n✓ Active LLM Provider: {config.get_provider_display_name()}")
        print(f"✓ Model: {config.model_id}")
        print(f"✓ API Key: {'Configured' if config.api_key else 'NOT SET!'}")
    except ValueError as e:
        print(f"\n✗ Configuration Error: {e}")
        print("\nPlease ensure your .env file has:")
        print("  - LLM_PROVIDER (gemini, openai, or openrouter)")
        print("  - LLM_MODEL_ID (model identifier)")
        print("  - Corresponding API key (GOOGLE_API_KEY, OPENAI_API_KEY, or OPENROUTER_API_KEY)")
        return False

    print("\n" + "=" * 70 + "\n")
    return True


def example_interactive_chat():
    """Example: Interactive chat with the agent."""
    print("Example 1: Interactive Chat Mode")
    print("-" * 70)

    # Create agent with default tools
    agent = create_agent(
        session_id="example_interactive",
        debug_mode=False,
    )

    print("Starting interactive CLI chat...")
    print("Type your requests and the agent will use SolidWorks tools to help you.\n")

    # Start CLI app (interactive mode)
    agent.cli_app(stream=True, markdown=True)


def example_programmatic_usage():
    """Example: Programmatic usage of the agent."""
    print("\nExample 2: Programmatic Usage")
    print("-" * 70)

    # Create agent
    agent = create_agent(
        session_id="example_programmatic",
        debug_mode=True,
        debug_level=1,
    )

    # Send a single request
    print("\nSending request: 'Run the default rotor shaft C2 workflow'\n")
    agent.print_response(
        "Run the default rotor shaft C2 workflow with all default parameters. "
        "Export to PDF and open the model when done."
    )


def example_custom_tools():
    """Example: Create agent with custom tool selection."""
    print("\nExample 3: Custom Tool Selection")
    print("-" * 70)

    from src.agents.solidworks_agent import (
        run_rotor_shaft_c2_default,
        check_solidworks_connection,
    )

    # Create agent with only specific tools
    agent = create_agent(
        tools=[
            check_solidworks_connection,
            run_rotor_shaft_c2_default,
        ],
        session_id="example_custom_tools",
        system_message="You are a SolidWorks rotor shaft specialist. Focus on C2 configurations.",
        debug_mode=False,
    )

    print("\nAgent created with limited tools:")
    print("  - check_solidworks_connection")
    print("  - run_rotor_shaft_c2_default")
    print("\nSending request...\n")

    agent.print_response("Check if SolidWorks is running, then run the default C2 workflow")


def example_provider_comparison():
    """Example: Show how to switch between providers."""
    print("\nExample 4: Switching Between Providers")
    print("-" * 70)

    print("\nCurrently using:")
    config = get_llm_config()
    print(f"  Provider: {config.get_provider_display_name()}")
    print(f"  Model: {config.model_id}")

    print("\nTo switch providers, update your .env file:")
    print("\n  For Gemini:")
    print("    LLM_PROVIDER=gemini")
    print("    LLM_MODEL_ID=gemini-2.5-flash")

    print("\n  For OpenAI:")
    print("    LLM_PROVIDER=openai")
    print("    LLM_MODEL_ID=gpt-4")

    print("\n  For OpenRouter (Claude):")
    print("    LLM_PROVIDER=openrouter")
    print("    LLM_MODEL_ID=anthropic/claude-3.5-sonnet")

    print("\n  For OpenRouter (GPT-4):")
    print("    LLM_PROVIDER=openrouter")
    print("    LLM_MODEL_ID=openai/gpt-4")

    print("\nThen restart your script. The agent will automatically use the new provider!")


if __name__ == "__main__":
    # Print configuration info
    if not print_config_info():
        exit(1)

    # Choose which example to run
    print("Available Examples:")
    print("  1. Interactive Chat Mode (CLI)")
    print("  2. Programmatic Usage")
    print("  3. Custom Tool Selection")
    print("  4. Provider Comparison Info")
    print("  5. Run All Non-Interactive Examples")

    choice = input("\nSelect an example (1-5): ").strip()

    if choice == "1":
        example_interactive_chat()
    elif choice == "2":
        example_programmatic_usage()
    elif choice == "3":
        example_custom_tools()
    elif choice == "4":
        example_provider_comparison()
    elif choice == "5":
        example_programmatic_usage()
        example_custom_tools()
        example_provider_comparison()
    else:
        print("\nInvalid choice. Running provider comparison info...")
        example_provider_comparison()
