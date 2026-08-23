with open("android/app/src/main/java/com/example/expensetracker/ui/ExpenseScreen.kt", "r") as f:
    content = f.read()

import re

# We need to make sure clipToBounds is properly applied or imported.
# In the previous patch, we added a comment about clipToBounds instead of using it because of import issues.
# Since LazyColumn content naturally clips inside Scaffold and uses padding, `clipToBounds()` might not be strictly necessary,
# but the task specifically requests it along with Modifier.background(MaterialTheme.colorScheme.background).

search_layout = """                            Column(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .background(appTheme.background)
                            ) {"""

replace_layout = """                            Column(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .background(appTheme.background)
                                    .androidx.compose.ui.draw.clipToBounds()
                            ) {"""

content = content.replace(search_layout, replace_layout)

# Let's import clipToBounds at the top just in case
if "import androidx.compose.ui.draw.clipToBounds" not in content:
    content = content.replace("import androidx.compose.ui.Modifier", "import androidx.compose.ui.Modifier\nimport androidx.compose.ui.draw.clipToBounds")

# Also fix the weird inline `import androidx.compose.ui.draw.clipToBounds // Add this line if needed, better to handle it globally. I will apply clipToBounds directly.`
content = content.replace("import androidx.compose.ui.draw.clipToBounds // Add this line if needed, better to handle it globally. I will apply clipToBounds directly.\n", "")


# Ensure `Modifier.clipToBounds()` works. Oh wait, my replace block was `.androidx.compose.ui.draw.clipToBounds()`. That's not valid syntax.
# It should be `Modifier.fillMaxWidth().background(appTheme.background).clipToBounds()`
# Let's rewrite the replacement:

search_layout2 = """                            Column(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .androidx.compose.ui.draw.clipToBounds()
                                    .background(appTheme.background)
                            ) {""" # Wait, I didn't write it that way.

content = content.replace(replace_layout, """                            Column(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .background(appTheme.background)
                                    .clipToBounds()
                            ) {""")


with open("android/app/src/main/java/com/example/expensetracker/ui/ExpenseScreen.kt", "w") as f:
    f.write(content)
