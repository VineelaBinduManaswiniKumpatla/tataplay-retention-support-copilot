import os
import time
import json
import pandas as pd

import mock_llm

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


# ==========================================
# Part D: Support Copilot
# ==========================================

API_URL = "https://openrouter.ai/api/v1/chat/completions"

MODEL_NAME = "openai/gpt-4o-mini"

LLM_STATS = {
    "total_requests": 0,
    "successful_requests": 0,
    "rate_limits": 0,
    "recovered_rate_limits": 0,
    "length_responses": 0
}


# Reset independent experiments

def reset_llm_stats():

    mock_llm.reset()

    for key in LLM_STATS:
        LLM_STATS[key] = 0


# ==========================================
# Task 1: Reliable LLM Client
# ==========================================

def call_llm(
    messages,
    max_tokens=300,
    temperature=0.0,
    url=API_URL,
    include_auth=True
):

    mode = os.getenv("LLM_MODE", "mock").lower()

    if mode == "live":

        import requests

        api_key = os.getenv("OPENROUTER_API_KEY")

        if not api_key:
            raise RuntimeError(
                "OPENROUTER_API_KEY is missing."
            )

        post_function = requests.post

    elif mode == "mock":

        api_key = "offline-mock"

        post_function = mock_llm.post

    else:
        raise ValueError(
            f"Unsupported LLM_MODE: {mode}"
        )

    headers = {
        "Content-Type": "application/json"
    }

    if include_auth:

        headers["Authorization"] = (
            f"Bearer {api_key}"
        )

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens
    }

    rate_limits_seen = 0

    # Initial attempt + maximum 3 retries

    for attempt in range(4):

        LLM_STATS["total_requests"] += 1

        response = post_function(
            url,
            headers=headers,
            json=payload,
            timeout=30
        )

        status = response.status_code

        if status == 200:

            result = response.json()

            choice = result["choices"][0]

            finish_reason = choice["finish_reason"]

            if finish_reason == "length":

                LLM_STATS["length_responses"] += 1

                print(
                    "Warning: finish_reason=length"
                )

            LLM_STATS["successful_requests"] += 1

            LLM_STATS["recovered_rate_limits"] += (
                rate_limits_seen
            )

            return choice["message"]["content"]

        elif status == 429:

            LLM_STATS["rate_limits"] += 1

            rate_limits_seen += 1

            if attempt == 3:

                raise RuntimeError(
                    "HTTP 429: Maximum retries exceeded."
                )

            wait_time = 0.05 * (2 ** attempt)

            time.sleep(wait_time)

        elif status == 400:

            raise RuntimeError(
                f"HTTP 400 Bad Request: {response.text}"
            )

        elif status == 401:

            raise RuntimeError(
                f"HTTP 401 Unauthorized: {response.text}"
            )

        elif status == 404:

            raise RuntimeError(
                f"HTTP 404 Not Found: {response.text}"
            )

        else:

            raise RuntimeError(
                f"HTTP {status}: {response.text}"
            )


# ==========================================
# LangChain Message Conversion
# ==========================================

def format_messages(prompt, **kwargs):

    formatted = prompt.format_messages(**kwargs)

    role_mapping = {
        "human": "user",
        "ai": "assistant",
        "system": "system"
    }

    return [
        {
            "role": role_mapping[message.type],
            "content": message.content
        }
        for message in formatted
    ]
    
    # ==========================================
# Task 1: Client Demonstrations
# ==========================================

if __name__ == "__main__":

    os.makedirs("outputs", exist_ok=True)

    print("--- Part D: Support Copilot ---")

    print(
        "LLM Mode:",
        os.getenv("LLM_MODE", "mock")
    )

    demo_messages = [
        {
            "role": "user",
            "content": "Hello"
        }
    ]

    # --------------------------------------
    # Demo 1: Missing Authorization Header
    # --------------------------------------

    reset_llm_stats()

    print("\n--- Demo 1: Missing Authorization ---")

    try:

        call_llm(
            demo_messages,
            include_auth=False
        )

    except RuntimeError as error:

        print(error)

    print(
        "Total Requests:",
        LLM_STATS["total_requests"]
    )

    # --------------------------------------
    # Demo 2: Wrong URL
    # --------------------------------------

    reset_llm_stats()

    print("\n--- Demo 2: Wrong URL ---")

    try:

        call_llm(
            demo_messages,
            url=API_URL + "/invalid"
        )

    except RuntimeError as error:

        print(error)

    print(
        "Total Requests:",
        LLM_STATS["total_requests"]
    )

    # --------------------------------------
    # Demo 3: Maximum Token Limit
    # --------------------------------------

    reset_llm_stats()

    print("\n--- Demo 3: Token Limit ---")

    short_response = call_llm(
        demo_messages,
        max_tokens=3
    )

    print("Response:", short_response)

    print(
        "Length Responses:",
        LLM_STATS["length_responses"]
    )

    # --------------------------------------
    # Demo 4: Conversation Memory
    # --------------------------------------

    reset_llm_stats()

    print("\n--- Demo 4: Conversation Memory ---")

    without_history = [
        {
            "role": "user",
            "content": "What is my name?"
        }
    ]

    print(
        "Without History:",
        call_llm(without_history)
    )

    with_history = [
        {
            "role": "user",
            "content": "My name is Priya"
        },
        {
            "role": "assistant",
            "content": "Hello Priya!"
        },
        {
            "role": "user",
            "content": "What is my name?"
        }
    ]

    print(
        "With History:",
        call_llm(with_history)
    )

    # --------------------------------------
    # Demo 5: Rate Limit Recovery
    # --------------------------------------

    reset_llm_stats()

    print("\n--- Demo 5: Rate Limit Recovery ---")

    for i in range(30):

        call_llm(demo_messages)

    print(
        "Successful Requests:",
        LLM_STATS["successful_requests"]
    )

    print(
        "Rate-Limited Responses:",
        LLM_STATS["rate_limits"]
    )

    print(
        "Recovered Rate Limits:",
        LLM_STATS["recovered_rate_limits"]
    )

    print(
        "Total API Requests:",
        LLM_STATS["total_requests"]
    )

    if os.getenv("LLM_MODE", "mock").lower() == "mock":

        assert LLM_STATS["successful_requests"] == 30

        assert LLM_STATS["rate_limits"] == 3

        assert LLM_STATS["total_requests"] == 33

        print("Rate Limit Verification: PASSED")

    # --------------------------------------
    # Additional Demo: Invalid Payload
    # --------------------------------------

    reset_llm_stats()

    print("\n--- Demo 6: Bad Request ---")

    try:

        call_llm([])

    except RuntimeError as error:

        print(error)

    print(
        "Total Requests:",
        LLM_STATS["total_requests"]
    )
    
        # ==========================================
    # Task 2: Ticket Classification
    # ==========================================

    tickets = pd.read_csv(
        "data/raw/tickets.csv"
    )

    few_shot_examples = pd.read_csv(
        "data/raw/few_shot_examples.csv"
    )

    valid_labels = [
        "billing",
        "signal",
        "plan_change",
        "cancellation"
    ]

    readable_tickets = tickets[
        ~tickets["text"].fillna("")
        .str.strip().isin(["", "..."])
    ].copy()

    print("\n--- Ticket Dataset ---")

    print("Total Tickets:", len(tickets))

    print("Readable Tickets:",
          len(readable_tickets))

    print("Unreadable Tickets:",
          len(tickets) - len(readable_tickets))

    print("Few-Shot Examples:",
          len(few_shot_examples))

    # Weak prompt

    weak_system = (
        "TICKET CLASSIFIER\n"
        "Classify the customer support ticket."
    )

    # Strong zero-shot prompt

    strong_system = (
        "TICKET CLASSIFIER\n"
        "You are a customer support ticket classifier. "
        "Classify the ticket into exactly one of "
        "these four labels: billing, signal, "
        "plan_change, cancellation. "
        "Reply with only the label."
    )

    # Prepare the 13 examples

    examples_text = "\n\n".join(
        f"Ticket: {row['text']}\n"
        f"Label: {row['label']}"
        for _, row in few_shot_examples.iterrows()
    )

    # Few-shot prompt

    few_shot_system = (
        strong_system
        + "\n\nClassification examples:\n"
        + examples_text
    )

    classification_prompts = {
        "weak": weak_system,
        "zero_shot": strong_system,
        "few_shot": few_shot_system
    }

    classifier_template = (
        ChatPromptTemplate.from_messages([
            ("system", "{system_prompt}"),
            ("human", "{ticket_text}")
        ])
    )

    text_parser = StrOutputParser()

    print("\n--- Weak System Prompt ---")
    print(weak_system)

    print("\n--- Strong Zero-Shot System Prompt ---")
    print(strong_system)

    print("\n--- Few-Shot System Prompt ---")
    print(few_shot_system)
    
        # ==========================================
    # Evaluate All Three Prompts
    # ==========================================

    classification_output = readable_tickets[
        [
            "ticket_id",
            "subscriber_id",
            "text",
            "true_category"
        ]
    ].copy()

    classification_summary = []

    for prompt_name, system_prompt in (
        classification_prompts.items()
    ):

        reset_llm_stats()

        predictions = []

        for ticket_text in readable_tickets["text"]:

            messages = format_messages(
                classifier_template,
                system_prompt=system_prompt,
                ticket_text=ticket_text
            )

            response = call_llm(
                messages,
                max_tokens=100
            )

            prediction = text_parser.invoke(
                response
            ).strip()

            predictions.append(prediction)

        prediction_column = (
            f"{prompt_name}_prediction"
        )

        classification_output[
            prediction_column
        ] = predictions

        valid_mask = classification_output[
            prediction_column
        ].isin(valid_labels)

        correct_mask = (
            classification_output[prediction_column]
            == classification_output["true_category"]
        )

        valid_count = int(valid_mask.sum())

        correct_count = int(correct_mask.sum())

        accuracy = (
            correct_count / len(readable_tickets) * 100
            if valid_count > 0
            else None
        )

        classification_summary.append({
            "Prompt": prompt_name,

            "Valid Labels": valid_count,

            "Correct": (
                correct_count
                if valid_count > 0
                else None
            ),

            "Accuracy (%)": accuracy,

            "Rate Limits Recovered":
                LLM_STATS["recovered_rate_limits"],

            "Total Requests":
                LLM_STATS["total_requests"]
        })

    classification_summary_df = pd.DataFrame(
        classification_summary
    )

    print("\n--- Classification Results ---")

    print(
        classification_summary_df.round(4)
        .to_string(index=False)
    )

    # ==========================================
    # Analyse Few-Shot Classification Errors
    # ==========================================

    few_shot_errors = classification_output[
        classification_output["few_shot_prediction"]
        != classification_output["true_category"]
    ]

    print("\n--- Few-Shot Misclassified Tickets ---")

    print(
        few_shot_errors[
            [
                "ticket_id",
                "text",
                "true_category",
                "few_shot_prediction"
            ]
        ].to_string(index=False)
    )

    print("\nTotal Few-Shot Errors:",
          len(few_shot_errors))

    # ==========================================
    # Save Classification Results
    # ==========================================

    classification_output.to_csv(
        "outputs/ticket_classification.csv",
        index=False
    )

    assert len(classification_output) == 146

    print("\nClassification Output Shape:",
          classification_output.shape)

    print(
        "ticket_classification.csv saved successfully."
    )
    
        # ==========================================
    # Task 3: Validated Ticket Extraction
    # ==========================================

    from typing import Literal

    from pydantic import (
        BaseModel,
        Field,
        ValidationError
    )

    from langchain_core.output_parsers import (
        PydanticOutputParser
    )

    from langchain_core.exceptions import (
        OutputParserException
    )

    class TicketRecord(BaseModel):

        subscriber_id: str | None

        category: Literal[
            "billing",
            "signal",
            "plan_change",
            "cancellation",
            "other"
        ]

        urgency: int = Field(ge=1, le=5)

        wants_refund: bool

    extraction_parser = PydanticOutputParser(
        pydantic_object=TicketRecord
    )

    # ==========================================
    # Pydantic Validation Demonstrations
    # ==========================================

    print("\n--- Pydantic Validation Demonstrations ---")

    validation_examples = {
        "String urgency": {
            "subscriber_id": "TP00001",
            "category": "billing",
            "urgency": "3",
            "wants_refund": True
        },

        "Invalid urgency": {
            "subscriber_id": "TP00001",
            "category": "billing",
            "urgency": 9,
            "wants_refund": True
        },

        "Invalid category": {
            "subscriber_id": "TP00001",
            "category": "refund",
            "urgency": 3,
            "wants_refund": True
        }
    }

    for name, example in (
        validation_examples.items()
    ):

        print(f"\nExample: {name}")

        try:

            record = TicketRecord.model_validate(
                example
            )

            print("Validation: PASSED")

            print(record.model_dump())

            print(
                "Urgency Data Type:",
                type(record.urgency).__name__
            )

        except ValidationError as error:

            print("Validation: FAILED")

            for detail in error.errors():

                print(
                    "Field:",
                    ".".join(
                        map(str, detail["loc"])
                    )
                )

                print(
                    "Error Type:",
                    detail["type"]
                )
                
        # ==========================================
    # Extraction Prompt
    # ==========================================

    extraction_template = ChatPromptTemplate.from_messages([
        (
            "system",
            "TICKET EXTRACTOR\n"
            "Extract structured information from "
            "the customer support ticket. "
            "Use null for subscriber_id if not mentioned. "
            "Do not invent missing information. "
            "Return valid JSON only.\n"
            "{format_instructions}"
        ),
        ("human", "{ticket_text}")
    ])

    print("\n--- Extraction Format Instructions ---")
    print(extraction_parser.get_format_instructions())

    def extract_ticket(ticket_text):

        messages = format_messages(
            extraction_template,
            ticket_text=ticket_text,
            format_instructions=(
                extraction_parser.get_format_instructions()
            )
        )

        last_error = None

        for attempt in range(3):

            try:

                response = call_llm(
                    messages,
                    max_tokens=300
                )

                json.loads(response)

                record = extraction_parser.invoke(response)

                return {
                    "status": "valid",
                    "attempts": attempt + 1,
                    "record": record.model_dump(),
                    "error": None
                }

            except (
                ValidationError,
                OutputParserException,
                json.JSONDecodeError
            ) as error:

                last_error = str(error)

                if attempt < 2:

                    messages.append({
                        "role": "assistant",
                        "content": response
                    })

                    messages.append({
                        "role": "user",
                        "content": (
                            "VALIDATION ERROR: "
                            + last_error
                            + "\nReturn corrected JSON "
                              "matching the required schema."
                        )
                    })

        return {
            "status": "manual_review",
            "attempts": 3,
            "record": None,
            "error": last_error
        }
                    # ==========================================
    # Run Extraction on All Tickets
    # ==========================================

    reset_llm_stats()

    extraction_results = []

    first_attempt_valid = 0

    valid_after_one_retry = 0

    valid_after_two_retries = 0

    manual_review_count = 0

    for _, ticket in tickets.iterrows():

        ticket_text = ticket["text"]

        if pd.isna(ticket_text):
            ticket_text = ""

        result = extract_ticket(
            ticket_text
        )

        output_record = {
            "ticket_id": ticket["ticket_id"],
            **result
        }

        extraction_results.append(
            output_record
        )

        if result["status"] == "manual_review":

            manual_review_count += 1

        elif result["attempts"] == 1:

            first_attempt_valid += 1

        elif result["attempts"] == 2:

            valid_after_one_retry += 1

        elif result["attempts"] == 3:

            valid_after_two_retries += 1

    first_attempt_failures = (
        len(tickets) - first_attempt_valid
    )

    print("\n--- Extraction Results ---")

    print("Total Tickets:",
          len(tickets))

    print("Valid First Attempt:",
          first_attempt_valid)

    print("Valid After One Retry:",
          valid_after_one_retry)

    print("Valid After Two Retries:",
          valid_after_two_retries)

    print("First Attempt Failures:",
          first_attempt_failures)

    print("Manual Review:",
          manual_review_count)

    print("Rate Limits Recovered:",
          LLM_STATS["recovered_rate_limits"])

    print("Successful API Requests:",
          LLM_STATS["successful_requests"])

    print("Total API Requests:",
          LLM_STATS["total_requests"])

    print("\n--- Manual Review Ticket IDs ---")

    for record in extraction_results:

        if record["status"] == "manual_review":

            print(record["ticket_id"])

    print("\n--- Sample Valid Extraction ---")

    first_valid_record = next(
        record
        for record in extraction_results
        if record["status"] == "valid"
    )

    print(
        json.dumps(
            first_valid_record,
            indent=2
        )
    )

    # ==========================================
    # Save JSONL Output
    # ==========================================

    with open(
        "outputs/ticket_extractions.jsonl",
        "w",
        encoding="utf-8"
    ) as file:

        for record in extraction_results:

            file.write(
                json.dumps(
                    record,
                    ensure_ascii=False
                ) + "\n"
            )

    assert len(extraction_results) == 150

    print("\nExtraction Records Saved:",
          len(extraction_results))

    print(
        "ticket_extractions.jsonl saved successfully."
    )
    
        # ==========================================
    # Task 4: Policy Assistant and RAG
    # ==========================================

    from pathlib import Path

    import chromadb

    from chromadb.utils.embedding_functions import (
        ONNXMiniLM_L6_V2
    )

    policy_directory = Path("data/policies")

    policy_files = sorted(
        policy_directory.glob("*.txt")
    )

    policy_documents = {
        path.name: path.read_text(
            encoding="utf-8"
        ).strip()
        for path in policy_files
    }

    print("\n--- Policy Documents ---")

    print("Total Policy Files:",
          len(policy_documents))

    for filename, content in policy_documents.items():

        print(
            filename,
            "- Characters:",
            len(content)
        )

    # ==========================================
    # Text Chunking Function
    # ==========================================

    def create_chunks(
        documents,
        chunk_size=400,
        overlap=60
    ):

        if not 0 <= overlap < chunk_size:

            raise ValueError(
                "Invalid chunk size or overlap."
            )

        chunks = []

        for filename, content in documents.items():

            start = 0

            chunk_number = 0

            while start < len(content):

                end = start + chunk_size

                chunk_text = content[start:end]

                chunks.append({
                    "chunk_id": (
                        f"{filename}_{chunk_number}"
                    ),
                    "source": filename,
                    "text": chunk_text
                })

                chunk_number += 1

                if end >= len(content):
                    break

                start = end - overlap

        return chunks

    policy_chunks = create_chunks(
        policy_documents,
        chunk_size=400,
        overlap=60
    )

    print("\n--- Policy Chunking ---")

    print("Chunk Size:", 400)

    print("Overlap:", 60)

    print("Total Chunks:",
          len(policy_chunks))

    chunk_counts = pd.DataFrame(
        policy_chunks
    )["source"].value_counts()

    print("\nChunks Per Policy:")

    print(chunk_counts)

    print("\n--- Sample Chunk ---")

    print(policy_chunks[0])
    
        # ==========================================
    # In-Memory ChromaDB Vector Store
    # ==========================================

    embedding_function = ONNXMiniLM_L6_V2()

    chroma_client = chromadb.EphemeralClient()

    def create_policy_collection(name, chunks):

        collection = chroma_client.create_collection(
            name=name,
            embedding_function=embedding_function,
            metadata={"hnsw:space": "cosine"}
        )

        collection.add(

            ids=[
                chunk["chunk_id"]
                for chunk in chunks
            ],

            documents=[
                chunk["text"]
                for chunk in chunks
            ],

            metadatas=[
                {"source": chunk["source"]}
                for chunk in chunks
            ]
        )

        return collection

    policy_collection = create_policy_collection(
        "policy_chunks_400",
        policy_chunks
    )

    print("\n--- ChromaDB Collection ---")

    print("Collection Name:",
          policy_collection.name)

    print("Stored Chunks:",
          policy_collection.count())

    print("Distance Metric: Cosine")

    print("Storage: In-memory")
    
        # ==========================================
    # Policy Retrieval Function
    # ==========================================

    def retrieve_policy(
        question,
        collection,
        top_k=3
    ):

        results = collection.query(
            query_texts=[question],
            n_results=top_k,
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

        retrieved = []

        for document, metadata, distance in zip(

            results["documents"][0],

            results["metadatas"][0],

            results["distances"][0]

        ):

            retrieved.append({
                "text": document,

                "source": metadata["source"],

                "similarity": 1 - float(distance)
            })

        return retrieved

    # ==========================================
    # Evaluate All Policy Questions
    # ==========================================

    policy_eval = pd.read_csv(
        "data/raw/policy_eval.csv",
        keep_default_na=False
    )

    retrieval_results = []

    for _, row in policy_eval.iterrows():

        retrieved = retrieve_policy(
            row["question"],
            policy_collection
        )

        retrieved_sources = [
            item["source"]
            for item in retrieved
        ]

        answerable = bool(
            row["expected_file"]
        )

        file_found = (
            row["expected_file"]
            in retrieved_sources
            if answerable
            else False
        )

        fact_found = (
            any(
                row["expected_fact"].lower()
                in item["text"].lower()
                for item in retrieved
            )
            if answerable
            else False
        )

        retrieval_results.append({
            "question": row["question"],

            "expected_file": row["expected_file"],

            "expected_fact": row["expected_fact"],

            "answerable": answerable,

            "top1_similarity":
                retrieved[0]["similarity"],

            "top3_sources":
                " | ".join(retrieved_sources),

            "correct_file_in_top3": file_found,

            "fact_in_top3": fact_found
        })

    retrieval_df = pd.DataFrame(
        retrieval_results
    )

    print("\n--- Policy Retrieval Evaluation ---")

    print(
        retrieval_df[
            [
                "question",
                "answerable",
                "top1_similarity",
                "correct_file_in_top3",
                "fact_in_top3"
            ]
        ].round(4).to_string(index=False)
    )

    answerable_rows = retrieval_df[
        retrieval_df["answerable"]
    ]

    unanswerable_rows = retrieval_df[
        ~retrieval_df["answerable"]
    ]

    min_answerable = (
        answerable_rows["top1_similarity"].min()
    )

    max_unanswerable = (
        unanswerable_rows["top1_similarity"].max()
    )

    similarity_margin = (
        min_answerable - max_unanswerable
    )

    rejection_threshold = (
        min_answerable + max_unanswerable
    ) / 2

    print("\n--- Retrieval Summary ---")

    print("Evaluation Questions:",
          len(retrieval_df))

    print("Answerable Questions:",
          len(answerable_rows))

    print("Unanswerable Questions:",
          len(unanswerable_rows))

    print("Correct Files in Top 3:",
          answerable_rows[
              "correct_file_in_top3"
          ].sum())

    print("Correct Facts in Top 3:",
          answerable_rows[
              "fact_in_top3"
          ].sum())

    print("Minimum Answerable Similarity:",
          round(min_answerable, 6))

    print("Maximum Answerable Similarity:",
          round(
              answerable_rows[
                  "top1_similarity"
              ].max(), 6
          ))

    print("Unanswerable Similarities:",
          unanswerable_rows[
              "top1_similarity"
          ].round(6).tolist())

    print("Similarity Margin:",
          round(similarity_margin, 6))

    print("Proposed Rejection Threshold:",
          round(rejection_threshold, 6))
    
        # ==========================================
    # Grounded Policy Assistant
    # ==========================================

    FALLBACK = (
        "I don't have enough information to answer that."
    )

    grounded_template = ChatPromptTemplate.from_messages([
        (
            "system",
            "POLICY ASSISTANT\n"
            "You are a customer support policy assistant. "
            "Answer using only the retrieved context. "
            "Do not invent policies or facts. "
            "If the context is insufficient, reply exactly: "
            + FALLBACK
        ),
        (
            "human",
            "CONTEXT:\n{context}\n"
            "QUESTION: {question}"
        )
    ])

    ungrounded_template = ChatPromptTemplate.from_messages([
        (
            "system",
            "POLICY ASSISTANT\n"
            "Answer the customer question."
        ),
        ("human", "{question}")
    ])

    def format_policy_context(retrieved):

        return "\n\n".join(
            f"[{item['source']}]\n{item['text']}"
            for item in retrieved
        )

    def answer_policy_question(question):

        retrieved = retrieve_policy(
            question,
            policy_collection
        )

        similarity = retrieved[0]["similarity"]

        if similarity < rejection_threshold:

            return FALLBACK, False

        context = format_policy_context(
            retrieved
        )

        messages = format_messages(
            grounded_template,
            context=context,
            question=question
        )

        answer = text_parser.invoke(
            call_llm(messages)
        ).strip()

        return answer, True

    # ==========================================
    # Evaluate Grounded Answers
    # ==========================================

    reset_llm_stats()

    grounded_answers = []

    model_calls = []

    for question in retrieval_df["question"]:

        before_calls = LLM_STATS["total_requests"]

        answer, called_model = answer_policy_question(
            question
        )

        after_calls = LLM_STATS["total_requests"]

        if not called_model:

            assert before_calls == after_calls

        grounded_answers.append(answer)

        model_calls.append(called_model)

    retrieval_df["grounded_answer"] = grounded_answers

    retrieval_df["model_called"] = model_calls

    print("\n--- Grounded Answer Evaluation ---")

    print("Questions Sent to Model:",
          sum(model_calls))

    print("Questions Rejected Before Model:",
          len(model_calls) - sum(model_calls))

    print("Rate Limits Recovered:",
          LLM_STATS["recovered_rate_limits"])

    print("Total API Requests:",
          LLM_STATS["total_requests"])

    retrieval_df["grounded_correct"] = [
        (
            row["expected_fact"].lower()
            in row["grounded_answer"].lower()
        )
        if row["answerable"]
        else row["grounded_answer"] == FALLBACK

        for _, row in retrieval_df.iterrows()
    ]

    print("\nCorrect Grounded Answers:")

    print(
        retrieval_df[
            retrieval_df["answerable"]
        ]["grounded_correct"].sum()
    )

    print("\nCorrect Fallback Answers:")

    print(
        retrieval_df[
            ~retrieval_df["answerable"]
        ]["grounded_correct"].sum()
    )

    print("\n--- Grounded Answers ---")

    for _, row in retrieval_df.iterrows():

        print("\nQuestion:", row["question"])

        print("Answer:", row["grounded_answer"])

        print("Model Called:", row["model_called"])

        print("Correct:", row["grounded_correct"])
        
            # ==========================================
    # Ungrounded Prompt Comparison
    # ==========================================

    reset_llm_stats()

    ungrounded_answers = []

    for question in retrieval_df["question"]:

        messages = format_messages(
            ungrounded_template,
            question=question
        )

        answer = text_parser.invoke(
            call_llm(messages)
        ).strip()

        ungrounded_answers.append(answer)

    retrieval_df["ungrounded_answer"] = (
        ungrounded_answers
    )

    retrieval_df["ungrounded_correct"] = [
        (
            row["expected_fact"].lower()
            in row["ungrounded_answer"].lower()
        )
        if row["answerable"]
        else row["ungrounded_answer"] == FALLBACK

        for _, row in retrieval_df.iterrows()
    ]

    print("\n--- Grounded vs Ungrounded Comparison ---")

    print(
        retrieval_df[
            [
                "question",
                "grounded_correct",
                "ungrounded_correct"
            ]
        ].to_string(index=False)
    )

    print("\nGrounded Correct:",
          retrieval_df["grounded_correct"].sum())

    print("Ungrounded Correct:",
          retrieval_df["ungrounded_correct"].sum())

    print("\n--- Example Answer Comparison ---")

    example = retrieval_df.iloc[0]

    print("Question:", example["question"])

    print("Expected Fact:", example["expected_fact"])

    print("Grounded Answer:", example["grounded_answer"])

    print("Ungrounded Answer:",
          example["ungrounded_answer"])
    
        # ==========================================
    # Keyword Retrieval Baseline
    # ==========================================

    import re

    stopwords = set(
        "the a an is of to for in on how what "
        "when who are do does i my be can after "
        "from it or and at by which why if than "
        "that me you this with was but not no "
        "have has am your please help".split()
    )

    def get_keywords(text):

        return set(
            re.findall(
                r"[a-z]+",
                text.lower()
            )
        ) - stopwords

    def keyword_retrieve(question, chunks, top_k=3):

        question_words = get_keywords(
            question
        )

        scored_chunks = []

        for chunk in chunks:

            chunk_words = get_keywords(
                chunk["text"]
            )

            score = len(
                question_words & chunk_words
            )

            scored_chunks.append({
                **chunk,
                "keyword_score": score
            })

        return sorted(
            scored_chunks,
            key=lambda item: item["keyword_score"],
            reverse=True
        )[:top_k]

    keyword_file_hits = []

    keyword_fact_hits = []

    for _, row in retrieval_df.iterrows():

        retrieved = keyword_retrieve(
            row["question"],
            policy_chunks
        )

        sources = [
            item["source"]
            for item in retrieved
        ]

        keyword_file_hits.append(
            row["expected_file"] in sources
            if row["answerable"]
            else False
        )

        keyword_fact_hits.append(
            any(
                row["expected_fact"].lower()
                in item["text"].lower()
                for item in retrieved
            )
            if row["answerable"]
            else False
        )

    retrieval_df["keyword_file_in_top3"] = (
        keyword_file_hits
    )

    retrieval_df["keyword_fact_in_top3"] = (
        keyword_fact_hits
    )

    print("\n--- Keyword Retrieval Baseline ---")

    print(
        "Keyword Correct Files in Top 3:",
        sum(keyword_file_hits)
    )

    print(
        "Keyword Correct Facts in Top 3:",
        sum(keyword_fact_hits)
    )

    print(
        "Semantic Correct Files in Top 3:",
        retrieval_df["correct_file_in_top3"].sum()
    )

    print(
        "Semantic Correct Facts in Top 3:",
        retrieval_df["fact_in_top3"].sum()
    )
    
        # ==========================================
    # Smaller Chunk Size Comparison
    # ==========================================

    small_chunks = create_chunks(
        policy_documents,
        chunk_size=200,
        overlap=30
    )

    small_collection = create_policy_collection(
        "policy_chunks_200",
        small_chunks
    )

    small_file_hits = []

    small_fact_hits = []

    for _, row in retrieval_df.iterrows():

        retrieved = retrieve_policy(
            row["question"],
            small_collection
        )

        sources = [
            item["source"]
            for item in retrieved
        ]

        small_file_hits.append(
            row["expected_file"] in sources
            if row["answerable"]
            else False
        )

        small_fact_hits.append(
            any(
                row["expected_fact"].lower()
                in item["text"].lower()
                for item in retrieved
            )
            if row["answerable"]
            else False
        )

    retrieval_df["small_chunk_file_in_top3"] = (
        small_file_hits
    )

    retrieval_df["small_chunk_fact_in_top3"] = (
        small_fact_hits
    )

    chunk_comparison = pd.DataFrame([
        {
            "Chunk Size": 400,
            "Overlap": 60,
            "Chunks": len(policy_chunks),
            "Correct Files": int(
                retrieval_df[
                    "correct_file_in_top3"
                ].sum()
            ),
            "Correct Facts": int(
                retrieval_df[
                    "fact_in_top3"
                ].sum()
            )
        },
        {
            "Chunk Size": 200,
            "Overlap": 30,
            "Chunks": len(small_chunks),
            "Correct Files": sum(small_file_hits),
            "Correct Facts": sum(small_fact_hits)
        }
    ])

    print("\n--- Chunk Size Comparison ---")

    print(
        chunk_comparison.to_string(index=False)
    )

    print("\n--- Small Chunk Missed Facts ---")

    print(
        retrieval_df.loc[
            retrieval_df["answerable"]
            & ~retrieval_df[
                "small_chunk_fact_in_top3"
            ],
            ["question", "expected_fact"]
        ].to_string(index=False)
    )

    # ==========================================
    # Save RAG Evaluation
    # ==========================================

    retrieval_df["rejection_threshold"] = (
        rejection_threshold
    )

    retrieval_df.to_csv(
        "outputs/rag_eval.csv",
        index=False
    )

    assert len(retrieval_df) == 16

    print("\nRAG Evaluation Output Shape:",
          retrieval_df.shape)

    print("rag_eval.csv saved successfully.")
    
        # ==========================================
    # Task 5: Personalised Retention Briefs
    # ==========================================

    import sqlite3
    import joblib
    import numpy as np

    from part_b import build_features

    priority_subscribers = pd.read_csv(
        "outputs/retention_priority.csv"
    )

    clean_subscribers = pd.read_csv(
        "data/clean/subscribers.csv"
    )

    clean_recharges = pd.read_csv(
        "data/clean/recharges.csv",
        parse_dates=["recharge_date"]
    )

    saved_model_bundle = joblib.load(
        "outputs/churn_model.joblib"
    )

    saved_model = saved_model_bundle["model"]

    saved_threshold = saved_model_bundle["threshold"]

    saved_features = saved_model_bundle[
        "feature_columns"
    ]

    rebuilt_features = build_features(
        clean_subscribers,
        clean_recharges
    )

    priority_features = priority_subscribers[
        ["subscriber_id", "churn_probability"]
    ].merge(
        rebuilt_features,
        on="subscriber_id",
        how="left",
        validate="one_to_one"
    )

    recalculated_probabilities = (
        saved_model.predict_proba(
            priority_features[saved_features]
        )[:, 1]
    )

    probability_match = np.allclose(
        recalculated_probabilities,
        priority_features["churn_probability"],
        rtol=0,
        atol=1e-12
    )

    print("\n--- Retention Model Verification ---")

    print("Priority Subscribers:",
          len(priority_features))

    print("Saved Model:",
          saved_model_bundle["model_name"])

    print("Saved Threshold:",
          saved_threshold)

    print("Probability Match:",
          probability_match)

    print(
        "Maximum Probability Difference:",
        np.max(
            np.abs(
                recalculated_probabilities
                - priority_features[
                    "churn_probability"
                ].to_numpy()
            )
        )
    )

    assert probability_match

    assert len(priority_features) == 15
    
        # ==========================================
    # Retrieve Subscriber Facts Using SQL
    # ==========================================

    subscriber_facts_query = """
        SELECT
            s.subscriber_id,
            s.tenure_months,

            COUNT(
                CASE
                    WHEN r.status = 'failed'
                    THEN 1
                END
            ) AS failed_recharges_6m

        FROM subscribers AS s

        LEFT JOIN recharges AS r
            ON s.subscriber_id = r.subscriber_id
            AND r.recharge_date >= '2025-10-01'
            AND r.recharge_date <= '2026-03-31'

        WHERE s.subscriber_id = ?

        GROUP BY
            s.subscriber_id,
            s.tenure_months
    """

    subscriber_facts = []

    with sqlite3.connect(
        "data/tataplay.db"
    ) as connection:

        for subscriber_id in (
            priority_subscribers["subscriber_id"]
        ):

            facts = pd.read_sql_query(
                subscriber_facts_query,
                connection,
                params=(subscriber_id,)
            )

            assert len(facts) == 1

            subscriber_facts.append(
                facts.iloc[0].to_dict()
            )

    subscriber_facts_df = pd.DataFrame(
        subscriber_facts
    )

    brief_data = priority_subscribers.merge(
        subscriber_facts_df,
        on="subscriber_id",
        how="left",
        validate="one_to_one"
    )

    # Compare SQL counts with rebuilt Part B features

    rebuilt_counts = rebuilt_features.set_index(
        "subscriber_id"
    )["n_failed_6m"]

    expected_failed_counts = (
        brief_data["subscriber_id"]
        .map(rebuilt_counts)
    )

    assert np.array_equal(
        brief_data["failed_recharges_6m"],
        expected_failed_counts
    )

    print("\n--- SQL Subscriber Facts ---")

    print(
        brief_data[
            [
                "subscriber_id",
                "tenure_months",
                "failed_recharges_6m"
            ]
        ].to_string(index=False)
    )

    print("SQL Feature Consistency: PASSED")
    
        # ==========================================
    # Assign Risk Bands
    # ==========================================

    def assign_risk_band(probability):

        if probability >= 0.40:
            return "High"

        elif probability >= 0.20:
            return "Medium"

        return "Low"

    brief_data["risk_band"] = (
        brief_data["churn_probability"]
        .apply(assign_risk_band)
    )

    print("\n--- Risk Band Distribution ---")

    print(
        brief_data["risk_band"].value_counts()
    )
    
        # ==========================================
    # Retention Brief Schema
    # ==========================================

    class RetentionBrief(BaseModel):

        subscriber_id: str

        risk_band: Literal[
            "High",
            "Medium",
            "Low"
        ]

        recommended_action: str

        policy_source: str

    brief_parser = PydanticOutputParser(
        pydantic_object=RetentionBrief
    )

    def expected_offer(band, tenure, failed):

        if band == "High" and failed >= 3:

            return (
                "Offer an auto-renew setup call "
                "and a 7 day grace extension."
            )

        elif band == "High" and tenure >= 12:

            return (
                "Offer a loyalty discount of 15 percent "
                "on the next three recharges."
            )

        elif band == "High":

            return (
                "Offer a free add-on pack for 2 months."
            )

        return (
            "No retention offer applies; "
            "keep monitoring the account."
        )

    brief_template = ChatPromptTemplate.from_messages([
        (
            "system",
            "RETENTION BRIEF\n"
            "You are a subscriber retention assistant. "
            "Use only the supplied subscriber facts "
            "and retrieved policy context. "
            "Recommend the applicable retention action. "
            "Do not invent offers. "
            "Return valid JSON only.\n"
            "{format_instructions}"
        ),
        (
            "human",
            "subscriber_id: {subscriber_id}\n"
            "risk_band: {risk_band}\n"
            "tenure_months: {tenure_months}\n"
            "failed_recharges_6m: {failed_recharges_6m}\n"
            "churn_probability: {churn_probability}\n"
            "POLICY CONTEXT:\n{context}"
        )
    ])
    
        # ==========================================
    # Generate Personalised Retention Briefs
    # ==========================================

    reset_llm_stats()

    retention_briefs = []

    for _, subscriber in brief_data.iterrows():

        subscriber_id = subscriber["subscriber_id"]

        band = subscriber["risk_band"]

        tenure = int(
            subscriber["tenure_months"]
        )

        failed = int(
            subscriber["failed_recharges_6m"]
        )

        probability = float(
            subscriber["churn_probability"]
        )

        # Retrieve relevant policy chunks

        retrieval_query = (
            f"Retention offers policy for {band} "
            f"churn risk subscriber with tenure "
            f"{tenure} months and {failed} failed "
            "recharges in six months. "
            "Loyalty discount, free add-on pack, "
            "auto-renew setup call, grace extension "
            "and retention offer eligibility."
        )

        retrieved = retrieve_policy(
            retrieval_query,
            policy_collection,
            top_k=3
        )

        context = format_policy_context(
            retrieved
        )

        messages = format_messages(
            brief_template,

            subscriber_id=subscriber_id,

            risk_band=band,

            tenure_months=tenure,

            failed_recharges_6m=failed,

            churn_probability=probability,

            context=context,

            format_instructions=(
                brief_parser
                .get_format_instructions()
            )
        )

        response = call_llm(
            messages,
            max_tokens=300
        )

        # Validate JSON and schema

        json.loads(response)

        brief = brief_parser.invoke(response)

        expected_action = expected_offer(
            band,
            tenure,
            failed
        )

        retrieved_sources = [
            item["source"]
            for item in retrieved
        ]

        # Consistency checks

        assert brief.subscriber_id == subscriber_id

        assert brief.risk_band == band

        assert brief.policy_source in retrieved_sources

        assert (
            brief.policy_source
            == "retention_offers_policy.txt"
        )

        assert (
            brief.recommended_action
            == expected_action
        ), (
            f"Incorrect offer for {subscriber_id}: "
            f"{brief.recommended_action}"
        )

        assert len(retrieved) == 3

        output_record = {
            **brief.model_dump(),

            "churn_probability": probability,

            "tenure_months": tenure,

            "failed_recharges_6m": failed,

            "revenue_at_risk_inr": float(
                subscriber["revenue_at_risk_inr"]
            ),

            "retrieved_sources": retrieved_sources,

            "validation_status": "passed"
        }

        retention_briefs.append(
            output_record
        )

        print(
            f"\n{subscriber_id} | "
            f"Risk: {band} | "
            f"Tenure: {tenure} | "
            f"Failed recharges: {failed}"
        )

        print(
            "Recommended Action:",
            brief.recommended_action
        )

        print(
            "Policy Source:",
            brief.policy_source
        )

        print("Validation: PASSED")
        
            # ==========================================
    # Save Retention Briefs
    # ==========================================

    assert len(retention_briefs) == 15

    assert len({
        record["subscriber_id"]
        for record in retention_briefs
    }) == 15

    with open(
        "outputs/retention_briefs.jsonl",
        "w",
        encoding="utf-8"
    ) as file:

        for record in retention_briefs:

            file.write(
                json.dumps(
                    record,
                    ensure_ascii=False
                ) + "\n"
            )

    retention_briefs_df = pd.DataFrame(
        retention_briefs
    )

    print("\n--- Retention Brief Summary ---")

    print(
        "Total Briefs:",
        len(retention_briefs)
    )

    print(
        "Validated Briefs:",
        (
            retention_briefs_df[
                "validation_status"
            ] == "passed"
        ).sum()
    )

    print("\nOffer Distribution:")

    print(
        retention_briefs_df[
            "recommended_action"
        ].value_counts()
    )

    print(
        "\nRate Limits Recovered:",
        LLM_STATS["recovered_rate_limits"]
    )

    print(
        "Total API Requests:",
        LLM_STATS["total_requests"]
    )

    print(
        "\nretention_briefs.jsonl saved successfully."
    )

    # ==========================================
    # Final Part D Output Verification
    # ==========================================

    required_outputs = [
        "outputs/ticket_classification.csv",
        "outputs/ticket_extractions.jsonl",
        "outputs/rag_eval.csv",
        "outputs/retention_briefs.jsonl"
    ]

    print("\n--- Part D Required Outputs ---")

    for output_path in required_outputs:

        exists = os.path.isfile(output_path)

        print(
            output_path,
            "- PASS" if exists else "- FAIL"
        )

        assert exists

    print("\nAll Part D output files verified.")

    print("Part D implementation completed.")
    