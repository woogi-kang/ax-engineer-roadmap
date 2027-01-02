"""LangSmith 계정이 있을 때만 실행해요. 환경 변수 LANGSMITH_API_KEY가 있어야 해요."""
from langsmith import Client

from dataset import DATASET
from evaluators import label_match, polite_reply
from review_graph import graph

client = Client()
NAME = "쇼핑몰 리뷰 분류"

if not client.has_dataset(dataset_name=NAME):
    client.create_dataset(NAME)
    client.create_examples(dataset_name=NAME, examples=DATASET)


def target(inputs: dict) -> dict:
    return graph.invoke(inputs)


results = client.evaluate(target, data=NAME, evaluators=[label_match, polite_reply], experiment_prefix="review-graph")
print(results)
