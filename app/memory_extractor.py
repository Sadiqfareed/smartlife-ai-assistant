
import json

from app.memory_database import (
    get_memories,
    save_memory,
    update_memory
)


ALLOWED_CATEGORIES = {
    "preference",
    "project",
    "goal",
    "learning",
    "technical_context"
}


def compare_with_existing_memory(
    new_memory,
    existing_memories,
    client,
    model
):
    """
    Compare a new memory with existing memories.

    Returns:
    NEW:
    The information is genuinely different from all existing memories.
    
    UPDATE:
    The new information adds genuinely new and useful details
    to an existing memory.
    
    DUPLICATE:The information is already represented by an existing memory,
    even if expressed using different words.

        None: Comparison failed.
    """

    # Only compare memories in the same category.
    matching_memories = [
        memory for memory in existing_memories
        if memory["category"] == new_memory["category"]
    ]

    if not matching_memories:
        return {
            "action": "NEW",
            "memory_id": None,
            "content": new_memory["content"]
        }

    # Prepare JSON-safe memory data.
    memories_for_prompt = [
        {
            "id": str(memory["id"]),
            "category": memory["category"],
            "content": memory["content"]
        }
        for memory in matching_memories
    ]

    prompt = f"""
You are a personal memory comparison assistant.

Compare the new memory with the existing memories.

New memory:
{json.dumps(new_memory, ensure_ascii=False)}

Existing memories:
{json.dumps(memories_for_prompt, ensure_ascii=False)}

Choose exactly one action:


DUPLICATE:
The new memory expresses the same information as an existing memory,
even if the wording is different.

A rephrasing, paraphrase, or explanation of an existing preference
is NOT a reason to update the memory.

UPDATE:
The new memory contains at least one genuinely new and useful detail
that is not already present in an existing memory.

Only update when the additional information changes or meaningfully
expands what we know.

When updating, preserve the existing useful information and add
only the genuinely new detail.

NEW:
The information is genuinely different from all existing memories.


Important rules:
- Compare meaning, not just wording.
- Only compare memories with the same category.
- Do not merge unrelated information.
- Do not invent facts or memory IDs.
- Preserve useful details when updating.
- Do not update memories merely to make their wording longer.
- A paraphrase is a duplicate, not an update.

Return valid JSON only.

Use this structure:

{{
    "action": "NEW",
    "memory_id": null,
    "content": "The resulting memory content"
}}
"""

    try:
        response = client.chat(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": prompt
                }
            ],
            format="json",
            think=False
        )

        result = json.loads(response.message.content)

        action = result.get("action")

        if action not in {"NEW", "UPDATE", "DUPLICATE"}:
            raise ValueError("Invalid comparison action")

        if action == "DUPLICATE":
            return {
                "action": "DUPLICATE",
                "memory_id": None,
                "content": None
            }

        if action == "UPDATE":
            memory_id = result.get("memory_id")

            matching_memory = next(
                (
                    memory for memory in matching_memories
                    if str(memory["id"]) == str(memory_id)
                ),
                None
            )

            if matching_memory is None:
                raise ValueError("Invalid memory ID returned")

            return {
                "action": "UPDATE",
                "memory_id": str(matching_memory["id"]),
                "content": result.get("content", "").strip()
            }

        content = result.get("content")

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Invalid new memory content")

        return {
            "action": "NEW",
            "memory_id": None,
            "content": content.strip()
        }

    except Exception as error:
        print("\nMemory comparison failed:", error)

        # Fail safely instead of creating a potential duplicate.
        return None


def extract_and_save_memories(user_message, client, model):
    """
    Extract useful, stable information from a user message
    and save new memories or update existing memories.
    """

    if not isinstance(user_message, str) or not user_message.strip():
        return []

    prompt = """
You are a personal memory extraction assistant.

Your task is to identify useful, stable information that the user
explicitly shares about themselves.

Prioritize these types of information:

1. Basic personal information:
   - Preferred name or name explicitly provided by the user.
   - Professional background and qualifications.

2. Long-term preferences:
   - Preferred response style.
   - Learning and working preferences.
   - Communication preferences.

3. Ongoing projects:
   - Project names and objectives.
   - Technologies, frameworks and tools being used.
   - Important long-term project decisions.

4. Long-term goals:
   - Career objectives.
   - Educational objectives.
   - Personal development goals.

5. Learning objectives:
   - Languages the user is learning.
   - Subjects and skills the user is studying.
   - Long-term learning plans.

6. Technical environment:
   - Operating systems.
   - Programming languages.
   - Development tools and frameworks.
   - Hardware and software environment.

IMPORTANT RULES:

- Extract names when the user explicitly introduces themselves.
- For example, "My name is Fareed" should be saved as:
  "The user's name is Fareed."
- Preserve the exact information provided by the user.
- Do not invent, assume or infer personal facts.
- Extract only information that may be useful in future conversations.
- Do not save temporary requests or one-time questions.
- Do not extract information about other people unless clearly
  relevant to the user's ongoing context.
- Do not extract sensitive personal information, including health
  conditions, religion, political beliefs, sexuality, criminal
  history, financial account details, passwords or precise addresses.
- Avoid extracting duplicate information.

Allowed categories:

preference
project
goal
learning
technical_context

Return valid JSON in this exact structure:

{
    "memories": [
        {
            "category": "preference",
            "content": "The user prefers step-by-step explanations."
        },
        {
            "category": "technical_context",
            "content": "The user's name is Fareed."
        }
    ]
}

Use the appropriate category for each memory.
Do not force information into an unrelated category.

If nothing useful should be remembered, return:

{"memories": []}

Return valid JSON only.
"""

    # Step 1: Extract memories.
    try:
        response = client.chat(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": prompt
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ],
            format="json",
            think=False
        )

        result = json.loads(response.message.content)

    except Exception as error:
        print("\nMemory extraction failed:", error)
        return []

    if not isinstance(result, dict):
        return []

    extracted = result.get("memories", [])

    if not isinstance(extracted, list):
        return []

    # Step 2: Retrieve existing memories.
    try:
        existing_memories = get_memories()

    except Exception as error:
        print("\nExisting memory retrieval failed:", error)
        return []

    saved_memories = []

    # Step 3: Validate and process extracted memories.
    for item in extracted:

        if not isinstance(item, dict):
            continue

        category = item.get("category")
        content = item.get("content")

        if not isinstance(category, str):
            continue

        if not isinstance(content, str):
            continue

        category = category.strip().lower()
        content = content.strip()

        if category not in ALLOWED_CATEGORIES:
            continue

        if not content:
            continue

        new_memory = {
            "category": category,
            "content": content
        }

        # Step 4: Check exact duplicates first.
        exact_duplicate = any(
            memory["category"] == category
            and memory["content"].strip().casefold()
            == content.casefold()
            for memory in existing_memories
        )

        if exact_duplicate:
            print("\n[SmartLife skipped an existing memory.]")
            continue

        # Step 5: Compare meaning using Qwen3.
        comparison = compare_with_existing_memory(
            new_memory,
            existing_memories,
            client,
            model
        )

        if comparison is None:
            continue

        action = comparison["action"]

        if action == "DUPLICATE":
            print("\n[SmartLife skipped a similar existing memory.]")
            continue

        try:

            # Step 6: Save a genuinely new memory.
            if action == "NEW":

                memory = save_memory(
                    category,
                    comparison["content"]
                )

                existing_memories.append(memory)
                saved_memories.append(memory)

            # Step 7: Update an existing memory.
            elif action == "UPDATE":

                updated_content = comparison["content"]

                if not isinstance(updated_content, str):
                    continue

                if not updated_content.strip():
                    continue

                memory_id = comparison["memory_id"]

                memory = update_memory(
                    memory_id,
                    content=updated_content.strip()
                )

                # Keep the local memory list synchronized.
                for existing in existing_memories:

                    if str(existing["id"]) == str(memory_id):

                        existing["content"] = updated_content.strip()
                        break

                saved_memories.append(memory)

        except Exception as error:
            print("\nMemory saving/updating failed:", error)

    return saved_memories
