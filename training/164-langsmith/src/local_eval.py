from dataset import DATASET
from evaluators import label_match, polite_reply
from review_graph import graph

scores = {"label_match": 0, "polite_reply": 0}
for example in DATASET:
    outputs = graph.invoke(example["inputs"])
    match = label_match(outputs, example["outputs"])
    polite = polite_reply(outputs)
    scores["label_match"] += match
    scores["polite_reply"] += polite
    print(f"{'O' if match else 'X'} {'O' if polite else 'X'}  {example['inputs']['review']}  → {outputs['label']}")
    if not polite:
        print("      답글:", outputs["reply"].replace("\n", " "))

print()
for name, score in scores.items():
    print(f"{name}: {score}/{len(DATASET)}")
