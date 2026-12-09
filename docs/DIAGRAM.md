# Block diagram: how the prompts flow

Boxes with a model name are calls to `claude-haiku-5-5`. Everything else is ordinary code. The diagram renders on GitHub and in most Markdown viewers that support Mermaid.

## New story

```mermaid
flowchart TD
    U([User: idea + age]) --> M{Similar story in memory?}
    M -- yes, user picks it --> SHOW
    M -- no, or user wants a new one --> C{Category already chosen?}
    C -- no --> R["Router (LLM)<br/>picks the category"]
    C -- yes --> S
    R --> S["Storyteller (LLM)<br/>shared rules + category arc + age band + example story"]
    S --> J["Judge (LLM)<br/>reason, then 1-5 score for 6 criteria"]
    J --> L["Code checks<br/>length, weighted average, floor, safety"]
    L --> P{Passed?}
    P -- yes --> SHOW
    P -- "no, fewer than 2 revisions used" --> F["Judge's fixes"]
    F --> V["Storyteller (LLM)<br/>rewrite with the fixes"]
    V --> J
    P -- "no, revisions used up" --> B["Keep the best draft"]
    B --> K{Safe?}
    K -- no --> D(["Declined: nothing shown"])
    K -- yes --> SHOW
    SHOW(["Story shown as a book"])
```

## After the story is shown

```mermaid
flowchart LR
    SHOW(["Story shown as a book"]) --> Q["Ask a question"]
    SHOW --> CH["Ask for a change"]
    SHOW --> RT["Like / dislike + reason"]
    SHOW --> T["Reading timer, history"]

    Q --> A["Answerer (LLM)<br/>only about this story"]
    A --> AU{Suitable?}
    AU -- yes --> ANS([Short answer])
    AU -- no --> FIX(["Fixed refusal line"])

    CH --> SC["Change screen (LLM)<br/>YES / NO"]
    SC -- NO --> DC(["Declined: story kept"])
    SC -- YES --> S2["Storyteller (LLM)<br/>apply the change"]
    S2 --> J2["Judge loop<br/>same as above, no length check"]
    J2 --> SHOW

    RT --> MEM[("Memory<br/>feedback.jsonl")]
    T --> DB[("Analytics<br/>SQLite")]
    MEM -. "disliked stories are not reused" .-> NEW["New story flow"]
```

## Who sends what to whom

| From | To | What is sent |
|---|---|---|
| User | Router | The idea, in words |
| Router | Code | One category name |
| User, router | Storyteller | The idea, plus the category, age band and an example story in the system prompt |
| Storyteller | Judge | The story text and the age |
| Judge | Code | Reason and score per criterion, and fixes |
| Code | Storyteller | The judge's fixes, when a draft does not pass |
| User | Change screen | The requested change and the age |
| User | Answerer | The question, the story and the recent chat |
| User | Memory | Like or dislike, with reasons |

## Why the code sits between the models

- The judge never rewrites the story. It only scores and suggests fixes, so the storyteller stays in charge of the writing.
- Length, pass or fail and the safety cut-off are decided in code, not by the model, so they cannot be talked around.
- A story with a safety score below 4 is never shown, even after revisions.
