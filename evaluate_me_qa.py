from openai import OpenAI
from KEY import KEY
import json
# import defaultdict
from collections import defaultdict
import random
from KEY import KEY
client = OpenAI(
    base_url='https://api.siliconflow.cn/v1',
    api_key=KEY
)



def get_model_response(context, question, model="Qwen/Qwen2.5-7B-Instruct"):


    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": f"{context}\n{question}"},
        ],
        stream=False,
    )
    return response.choices[0].message.content


def evaluate_sample(model_answer, ground_truth):
    model_answer = model_answer.lower()
    ground_truth = ground_truth.lower()
    if model_answer == ground_truth:
        return 1
    else:
        return 0

def evaluate_sample_herbs(model_answer, ground_truth):
    """
    Evaluate prescription responses by checking if key elements are present
    """
    # Normalize both strings
    model_answer = model_answer.lower().strip().replace('、', ',').replace('，', ',')
    ground_truth = ground_truth.lower().strip().replace('、', ',').replace('，', ',')
    
    # Split into sets of items
    model_items = set([item.strip() for item in model_answer.split(',') if item.strip()])
    ground_items = set([item.strip() for item in ground_truth.split(',') if item.strip()])
    
    # Calculate precision and recall
    if len(model_items) == 0 and len(ground_items) == 0:
        return 1.0
    if len(model_items) == 0 or len(ground_items) == 0:
        return 0.0
    
    # Intersection of items
    intersection = model_items.intersection(ground_items)
    
    # Precision: how many of model's items are correct
    precision = len(intersection) / len(model_items) if len(model_items) > 0 else 0
    
    # Recall: how many of ground truth items were found
    recall = len(intersection) / len(ground_items) if len(ground_items) > 0 else 0
    
    # F1 score
    if precision + recall == 0:
        return 0.0
    f1 = 2 * (precision * recall) / (precision + recall)
    
    return f1

def evaluate_sample_Symptom(model_answer, ground_truth):
    """
    Evaluate symptom responses similarly to herbs
    """
    # Normalize both strings
    model_answer = model_answer.lower().strip().replace('、', ',').replace('，', ',')
    ground_truth = ground_truth.lower().strip().replace('、', ',').replace('，', ',')
    
    # Split into sets of items
    model_items = set([item.strip() for item in model_answer.split(',') if item.strip()])
    ground_items = set([item.strip() for item in ground_truth.split(',') if item.strip()])
    
    # Calculate F1 score
    if len(model_items) == 0 and len(ground_items) == 0:
        return 1.0
    if len(model_items) == 0 or len(ground_items) == 0:
        return 0.0
    
    intersection = model_items.intersection(ground_items)
    
    precision = len(intersection) / len(model_items) if len(model_items) > 0 else 0
    recall = len(intersection) / len(ground_items) if len(ground_items) > 0 else 0
    
    if precision + recall == 0:
        return 0.0
    f1 = 2 * (precision * recall) / (precision + recall)
    
    return f1

def evaluate_sample_Evolution(model_answer, ground_truth):
    """
    Evaluate symptom responses similarly to herbs
    """
    # Normalize both strings
    model_answer = model_answer.lower().strip().replace('、', ',').replace('，', ',')
    ground_truth = ground_truth.lower().strip().replace('、', ',').replace('，', ',')
    
    # Split into sets of items
    model_items = set([item.strip() for item in model_answer.split(',') if item.strip()])
    ground_items = set([item.strip() for item in ground_truth.split(',') if item.strip()])
    
    # Calculate F1 score
    if len(model_items) == 0 and len(ground_items) == 0:
        return 1.0
    if len(model_items) == 0 or len(ground_items) == 0:
        return 0.0
    
    intersection = model_items.intersection(ground_items)
    
    precision = len(intersection) / len(model_items) if len(model_items) > 0 else 0
    recall = len(intersection) / len(ground_items) if len(ground_items) > 0 else 0
    
    if precision + recall == 0:
        return 0.0
    f1 = 2 * (precision * recall) / (precision + recall)
    
    return f1

data = []
data_by_type = defaultdict(list)
with open("data/timeline_qa_testset_sampled.json", "r", encoding="utf-8") as f:
    # for line in f:
    #     line = line.strip()
    #     if line:  # Skip empty lines
    #         try:
    #             item = json.loads(line)
    #             data.append(json.loads(line))
    #             # data_by_type[item["type"]].append(item)
    #         except json.JSONDecodeError as e:
    #             print(f"Error parsing line: {line}")
    #             print(f"Error: {e}")
    data = json.load(f)


# sampled_data = []

# for type_key, items in data_by_type.items():
#     if len(items) > 200:
#         sampled_data.extend(random.sample(items, 200))
#     else:
#         sampled_data.extend(items)
#     sampled_data.append(item)
#     print(f"Type '{type_key}': {len(sampled_data)} samples")

# print(f"Total sampled data: {len(sampled_data)} items")


# with open("data/timeline_qa_testset_sampled.json", "w", encoding="utf-8") as f:
#     json.dump(sampled_data, f, ensure_ascii=False, indent=2)

# print(len(data))

result = {}
for i, item in enumerate(data):
    context = item["context"]
    question = item["question"]
    ground_truth = item["answer"]
    question_type = item["type"]
    print(f"Processing item {i+1}/{len(data)}: {question}")

    # print(f"Question: {question}")
    if question_type == "Symptom Onset":
        question = question + " 请直接回答第几次，例如第1次"

    if question_type == "Symptom Persistence":
        question = question + " 请直接回答是或否，例如是"
        
    if question_type == "Prescription Removal":
        question = question + " 请直接回答移除的药物，例如北沙参、地黄"
    
    if question_type == "Prescription Addition":
        question = question + " 请直接回答添加的药物，例如北沙参、地黄"

    if question_type == "Symptom Evolution":
        question = question + " 请直接回答增加的核心症状，例如口苦、多汗"

    try:
        model_answer = get_model_response(context, question)
        print(f"Model Answer: {model_answer}")
    except Exception as e:
        print(f"Error: {e}")
        continue
    if question_type == 'Prescription Addition' or question_type == 'Prescription Removal':
        result[question_type] = result.get(question_type, 0) + evaluate_sample_herbs(model_answer, ground_truth)
    elif question_type == 'Symptom Onset':
        result[question_type] = result.get(question_type, 0) + evaluate_sample_Symptom(model_answer, ground_truth)
    elif question_type == 'Symptom Evolution':
        result[question_type] = result.get(question_type, 0) + evaluate_sample_Evolution(model_answer, ground_truth)
    else:
        result[question_type] = result.get(question_type, 0) + evaluate_sample(model_answer, ground_truth)

print(result)