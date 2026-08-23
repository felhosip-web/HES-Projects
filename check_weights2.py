with open("android/app/src/main/java/com/example/expensetracker/ui/ExpenseScreen.kt", "r") as f:
    content = f.read()

idx = content.find("// Month columns")
print(content[idx:idx+1500])
