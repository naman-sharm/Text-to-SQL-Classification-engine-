
from engine.nlu_engine import NLUEngine
from engine.clarification_engine import ClarificationEngine

nlu = NLUEngine()
clarification = ClarificationEngine()

# User's original question
question = "Show me employees with salary"

print("USER:", question)

# Understand question
nlu_result = nlu.process_query(question)

# Check ambiguity
result = clarification.analyze(nlu_result)

print("\nSYSTEM:", result["question"])

# User provides clarification
answer = "Above 40000"

print("\nUSER ANSWER:", answer)

# Resolve clarification
final_result = clarification.process_answer(answer)

print("\nRESOLVED RESULT:")
print(final_result)
