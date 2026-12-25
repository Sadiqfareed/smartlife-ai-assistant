
from app.memory_database import (
    get_memories,
    update_memory,
    delete_memory
)

from app.agent import (
    ask_agent,
    generate_conversation_title,
    client,
    MODEL
)

from app.memory_extractor import extract_and_save_memories

from app.conversation_database import (
    create_conversation,
    save_message,
    get_conversation_history,
    list_conversations,
    rename_conversation,
    delete_conversation
)


def show_conversations():

    conversations = list_conversations()

    if not conversations:
        print("\nNo previous conversations found.")
        return

    print("\nPrevious conversations:")

    for conversation in conversations:
        print(
            f"\nTitle: {conversation['title']}"
            f"\nID: {conversation['id']}"
            f"\nLast updated: {conversation['updated_at']}"
        )


def show_memories_menu():

    memories = get_memories()

    print("\n" + "=" * 55)
    print("          SMARTLIFE PERSONAL MEMORIES")
    print("=" * 55)

    if not memories:
        print("\nNo saved memories found.")
        return

    for number, memory in enumerate(memories, start=1):

        print(f"\nMemory #{number}")
        print(f"ID: {memory['id']}")
        print(f"Category: {memory['category']}")
        print(f"Content: {memory['content']}")
        print(f"Created: {memory['created_at']}")
        print("-" * 55)

    print(f"\nTotal saved memories: {len(memories)}")


def search_memories_menu():

    keyword = input(
        "\nEnter a keyword or category to search: "
    ).strip().lower()

    if not keyword:
        print("\nSearch cannot be empty.")
        return

    memories = get_memories()

    results = [
        memory for memory in memories
        if keyword in memory["category"].lower()
        or keyword in memory["content"].lower()
    ]

    print("\n" + "=" * 55)
    print("          MEMORY SEARCH RESULTS")
    print("=" * 55)

    if not results:
        print("\nNo matching memories found.")
        return

    for number, memory in enumerate(results, start=1):

        print(f"\nMemory #{number}")
        print(f"ID: {memory['id']}")
        print(f"Category: {memory['category']}")
        print(f"Content: {memory['content']}")
        print("-" * 55)

    print(f"\nFound {len(results)} matching memories.")


def update_memory_menu():

    memories = get_memories()

    if not memories:
        print("\nNo saved memories available to update.")
        return

    show_memories_menu()

    memory_id = input(
        "\nEnter the memory ID to update: "
    ).strip()

    new_category = input(
        "Enter new category (press Enter to keep unchanged): "
    ).strip()

    new_content = input(
        "Enter new content (press Enter to keep unchanged): "
    ).strip()

    if not new_category and not new_content:
        print("\nNo changes provided.")
        return

    try:
        result = update_memory(
            memory_id,
            category=new_category or None,
            content=new_content or None
        )

        print("\nMemory updated successfully!")
        print(f"Category: {result['category']}")
        print(f"Content: {result['content']}")

    except ValueError as error:
        print(f"\nSmartLife: {error}")


def delete_memory_menu():

    memories = get_memories()

    if not memories:
        print("\nNo saved memories available to delete.")
        return

    show_memories_menu()

    memory_id = input(
        "\nEnter the memory ID to delete: "
    ).strip()

    selected_memory = next(
        (
            memory for memory in memories
            if memory["id"] == memory_id
        ),
        None
    )

    if selected_memory is None:
        print("\nSmartLife: Memory not found.")
        return

    print("\nSelected memory:")
    print(f"Category: {selected_memory['category']}")
    print(f"Content: {selected_memory['content']}")

    confirmation = input(
        "\nPermanently delete this memory? (yes/no): "
    ).strip().lower()

    if confirmation != "yes":
        print("\nDeletion cancelled.")
        return

    try:
        result = delete_memory(memory_id)

        if result["success"]:
            print("\nMemory deleted successfully!")

    except ValueError as error:
        print(f"\nSmartLife: {error}")



def rename_conversation_menu():
    conversations = list_conversations()

    if not conversations:
        print("\nNo conversations available to rename.")
        return

    show_conversations()

    conversation_id = input(
        "\nEnter the conversation ID to rename: "
    ).strip()

    new_title = input(
        "Enter the new conversation title: "
    ).strip()

    result = rename_conversation(
        conversation_id,
        new_title
    )

    if "error" in result:
        print("\nSmartLife:", result["error"])
    else:
        print(
            f"\nConversation renamed successfully: "
            f"{result['title']}"
        )


def delete_conversation_menu():
    conversations = list_conversations()

    if not conversations:
        print("\nNo conversations available to delete.")
        return

    show_conversations()

    conversation_id = input(
        "\nEnter the conversation ID to delete: "
    ).strip()

    confirmation = input(
        "Are you sure you want to permanently delete this "
        "conversation and its messages? (yes/no): "
    ).strip().lower()

    if confirmation != "yes":
        print("\nDeletion cancelled.")
        return

    result = delete_conversation(conversation_id)

    if "error" in result:
        print("\nSmartLife:", result["error"])
    else:
        print("\nSmartLife:", result["message"])




def start_new_conversation():

    conversation = create_conversation("New conversation")

    print("\nStarted a new conversation.")
    print(f"Conversation ID: {conversation['id']}")
    print("The title will be generated from your first message.")

    return conversation



def resume_conversation():

    show_conversations()

    conversation_id = input(
        "\nEnter conversation ID: "
    ).strip()

    history = get_conversation_history(conversation_id)

    if isinstance(history, dict) and "error" in history:
        print("\nSmartLife:", history["error"])
        return None, None

    conversation = next(
        (
            item for item in list_conversations()
            if item["id"] == conversation_id
        ),
        None
    )

    if conversation is None:
        print("\nSmartLife: Conversation not found.")
        return None, None

    print(f"\nResumed: {conversation['title']}")
    print(f"Loaded {len(history)} previous messages.")

    return conversation, history


def main():

    print("=" * 55)
    print("       SMARTLIFE AI ASSISTANT")
    print("=" * 55)

    print("\nLocal model: Qwen3:8b")
    print("Task management: Enabled")
    print("Persistent conversation memory: Enabled")

    while True:

        print("\n1. Start new conversation")
        print("2. Resume previous conversation")
        print("3. List conversations")
        print("4. Rename conversation")
        print("5. Delete conversation")
        print("6. View saved memories")
        print("7. Search saved memories")
        print("8. Update saved memory")
        print("9. Delete saved memory")
        print("10. Exit")

        choice = input("\nSelect an option: ").strip()

        if choice == "1":

            conversation = start_new_conversation()
            history = []

        elif choice == "2":

            conversation, history = resume_conversation()

            if conversation is None:
                continue

        elif choice == "3":

            show_conversations()
            continue

        elif choice == "4":

            rename_conversation_menu()
            continue

        elif choice == "5":

            delete_conversation_menu()
            continue

        elif choice == "6":
            show_memories_menu()
            continue

        elif choice == "7":

            search_memories_menu()
            continue

        elif choice == "8":
            update_memory_menu()
            continue

        elif choice == "9":
            delete_memory_menu()
            continue

        elif choice == "10":
            print("\nSmartLife: Goodbye!")
            break

        else:

            print("\nInvalid option. Please try again.")
            continue

        conversation_id = conversation["id"]

        print("\nType 'back' to return to the main menu.")
        print("Type 'exit' to quit.\n")

        while True:

            try:

                user_message = input("You: ").strip()

                if not user_message:
                    continue

                if user_message.lower() == "back":
                    break

                if user_message.lower() in ["exit", "quit", "/bye"]:
                    print("\nSmartLife: Goodbye!")
                    return

                # Generate a title from the first message only.
                if (
                    not history
                    and conversation["title"] == "New conversation"
                ):
                    new_title = generate_conversation_title(
                        user_message
                    )

                    rename_conversation(
                        conversation_id,
                        new_title
                    )

                    conversation["title"] = new_title

                    print(f"\nConversation title: {new_title}")

                # Save the user's message.
                save_message(
                    conversation_id,
                    "user",
                    user_message
                )

                # Ask the AI agent.
                answer, history = ask_agent(
                    user_message,
                    history
                )

                print("\nSmartLife:", answer, "\n")

                save_message(
                    conversation_id,
                    "assistant",
                    answer
                )
                saved_memories = extract_and_save_memories(
                    user_message,
                    client,
                    MODEL
                    )
                if saved_memories:
                    count = len(saved_memories)
                    word = "memory" if count == 1 else "memories"
                    print(f"\n[SmartLife saved {count} new personal {word}.]")
                    
            except KeyboardInterrupt:

                print("\n\nReturning to main menu.")
                break

            except Exception as error:

                print("\nApplication error:", error)


if __name__ == "__main__":
    main()
