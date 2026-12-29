
import json
from datetime import datetime
from pathlib import Path

from autogen import UserProxyAgent, GroupChat, GroupChatManager

from config.settings import get_llm_config

from agents.agent_factory import (
    create_researcher,
    create_coder,
    create_reviewer
)


def create_agent_team(llm_config):
    researcher = create_researcher(llm_config)
    coder = create_coder(llm_config)
    reviewer = create_reviewer(llm_config)

    return researcher, coder, reviewer


def create_user_proxy():
    return UserProxyAgent(
        name="User",
        human_input_mode="NEVER",
        code_execution_config=False
    )



def create_group_chat(user_proxy, researcher, coder, reviewer, llm_config):

    def custom_speaker_selection(last_speaker, groupchat):

        if last_speaker is user_proxy:
            return researcher

        if last_speaker is researcher:
            return coder

        if last_speaker is coder:
            return reviewer

        if last_speaker is reviewer:
            last_message = groupchat.messages[-1].get("content", "")

            if "APPROVED" in last_message.upper():
                return None

            return coder

        return None

    chat = GroupChat(
        agents=[
            user_proxy,
            researcher,
            coder,
            reviewer
        ],
        messages=[],
        max_round=10,
        speaker_selection_method=custom_speaker_selection
    )

    manager = GroupChatManager(
        groupchat=chat,
        llm_config=llm_config
    )

    return manager



def save_conversation(chat_history):
    output_dir = Path("outputs")
    output_dir.mkdir(parents=True, exist_ok=True)

    filename = datetime.now().strftime(
        "session_%Y%m%d_%H%M%S.json"
    )

    output_file = output_dir / filename

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(
            chat_history,
            file,
            indent=4,
            ensure_ascii=False,
            default=str
        )

    return output_file


def main():
    print("\n======================================")
    print("     MULTI-AGENT AI ASSISTANT")
    print("======================================")

    llm_config = get_llm_config()

    researcher, coder, reviewer = create_agent_team(llm_config)

    user_proxy = create_user_proxy()

    manager = create_group_chat(
        user_proxy,
        researcher,
        coder,
        reviewer,
        llm_config
    )

    task = input("\nEnter your development requirement: ").strip()

    if not task:
        print("Please enter a valid requirement.")
        return

    message = f"""
Complete the following development task:

{task}

Follow this workflow:

1. Researcher analyzes the requirement and shares findings.
2. Coder creates the implementation.
3. Reviewer evaluates the implementation.
4. If improvements are required, Coder revises the work.
5. Reviewer checks the revised implementation.
6. Provide a final summary of the work.

The Reviewer should clearly state APPROVED
when the implementation meets the requirements.
"""

    print("\nStarting multi-agent collaboration...\n")

    result = user_proxy.initiate_chat(
        manager,
        message=message
    )

    output_file = save_conversation(result.chat_history)

    print("\n======================================")
    print("     WORKFLOW COMPLETED")
    print("======================================")
    print(f"Conversation saved: {output_file}")


if __name__ == "__main__":
    main()
