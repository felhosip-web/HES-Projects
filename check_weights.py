import re

with open("android/app/src/main/java/com/example/expensetracker/ui/ExpenseScreen.kt", "r") as f:
    content = f.read()

# I already modified the structure in my first `patch.py` run to use `Modifier.weight(1f)` !
# Let's verify by printing the layout code of the table

search_str = """                                Row(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(vertical = 8.dp)
                                ) {"""

if search_str in content:
    idx = content.find(search_str)
    print(content[idx:idx+1500])
