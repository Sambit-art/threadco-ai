# from sentence_transformers import SentenceTransformer
# sentences = ["This is an example sentence", "Each sentence is converted"]
#
# model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
# embeddings = model.encode(sentences)
# print(embeddings)

import time
from transformers import AutoModel
model = AutoModel.from_pretrained("mradermacher/Qwen3.5-0.8B-Base-i1-GGUF", device_map="auto")

# Start measuring total execution time
program_start = time.perf_counter()

pipe = pipeline("text-generation", model="mlx-community/Qwen3.5-0.8B-8bit")

messages = [
    {
        "role": "user",
        "content": """
You are an ATM maintenance assistant.
Answer the question using ONLY the provided retrieved context.
Do not introduce information that is not present in the context.
If the answer cannot be found in the context, explicitly say so.

RETRIEVED CONTEXT:

[Chunk 1]
The ATM cash dispenser is responsible for dispensing cash to customers
after successful transaction authorization. It consists of several
components, including the dispenser motor, pick mechanism, transport
rollers, and cash-presenting mechanism.

[Chunk 2]
The dispenser motor controls the movement of the cash dispensing
mechanism. If the motor fails or operates inconsistently, the ATM may
experience cash dispensing failures, slow dispensing, or mechanical errors.

[Chunk 3]
The pick mechanism separates individual banknotes from the cash cassette.
Common issues include double picking, failure to pick notes, and note jams.
Dust accumulation, worn pick rollers, and damaged separation pads can
contribute to these problems.

[Chunk 4]
Transport rollers move the picked banknotes from the cassette toward
the customer presentation slot. Worn or dirty rollers may cause
banknotes to slip, become misaligned, or get stuck during transportation.

[Chunk 5]
The cash-presenting mechanism delivers the processed banknotes to the
customer. If this mechanism fails, the ATM may successfully pick and
transport cash internally but fail to present it to the customer.

[Chunk 6]
When investigating a cash dispensing failure, technicians should first
identify the error symptoms and inspect the dispenser status logs.
Based on the symptoms, they should investigate the motor, pick mechanism,
transport rollers, and cash-presenting mechanism.

QUESTION:

An ATM transaction is successfully authorized, but the customer does
not receive any cash. The dispenser logs indicate that banknotes were
successfully picked from the cassette and transported internally,
but the cash was never presented to the customer.

Which ATM component is the most likely source of the problem, and why?
"""
    },
]

# Measure inference time separately
inference_start = time.perf_counter()

response = pipe(
    messages,
    max_new_tokens=300,
    do_sample=False
)

inference_end = time.perf_counter()

print("\nLLM Response:")
print(response[0]["generated_text"])

# Calculate execution times
program_end = time.perf_counter()

print("\n========== Execution Time ==========")
print(f"Inference time : {inference_end - inference_start:.2f} seconds")
print(f"Total time     : {program_end - program_start:.2f} seconds")
print("====================================")