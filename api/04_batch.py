"""Message Batches: submit, poll, then match results by custom_id (they can come back in any order).

Run: ../run.sh --credits api/04_batch.py   (usually minutes; a batch may take up to 24 h)
"""
import time

from apicommon import CREAM, GREY, ORANGE, PEACH, MODEL, client, paint

reviews = {"rev-001": "Loved the Guji, so fruity!", "rev-002": "Bag arrived torn, very annoyed.",
           "rev-003": "Fine coffee, slow delivery.", "rev-004": "The grinder broke after two days."}
batch = client.messages.batches.create(requests=[
    {"custom_id": cid, "params": {"model": MODEL, "max_tokens": 5, "messages": [
        {"role": "user", "content": f"One word, positive/negative/mixed: {text}"}]}}
    for cid, text in reviews.items()])
print(paint(PEACH, f"submitted {batch.id}: {len(reviews)} requests"))
t0 = time.time()
while (b := client.messages.batches.retrieve(batch.id)).processing_status != "ended":
    print(paint(GREY, f"  {int(time.time() - t0):>4} s  {b.processing_status}  {b.request_counts}"))
    time.sleep(15)
print(paint(PEACH, f"ended after {int(time.time() - t0)} s; results in arrival order:"))
for res in client.messages.batches.results(batch.id):
    label = res.result.message.content[0].text.strip() if res.result.type == "succeeded" else res.result.type
    print(paint(ORANGE, f"  {res.custom_id}") + paint(CREAM, f"  {label:<10}") + paint(GREY, f"  {reviews[res.custom_id]}"))
