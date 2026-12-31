from alerts import BASE

wrong = BASE.model_copy(update={"night": {"start": 22}})
print(wrong.night)

night = BASE.night.model_copy(update={"start": 22})
right = BASE.model_copy(update={"night": night})
print(right.night)
