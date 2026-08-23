import re

with open("android/app/src/main/java/com/example/expensetracker/ui/ExpenseScreen.kt", "r") as f:
    content = f.read()

search_block = """                // Transactions List
                val filteredExpenses = expenses.filter {
                    val matchesSearch = it.description.contains(searchQuery, ignoreCase = true) ||
                                        it.category.contains(searchQuery, ignoreCase = true)
                    val matchesType = when (typeFilter) {
                        incomeFilterName -> it.type == "income"
                        expenseFilterName -> it.type == "expense"
                        else -> true
                    }
                    matchesSearch && matchesType
                }

                if (filteredExpenses.isEmpty()) {
                    item {
                        Box(
                            modifier = Modifier.fillMaxWidth().padding(32.dp),
                            contentAlignment = Alignment.Center
                        ) {
                            Text(stringResource(R.string.no_recent_transactions), color = appTheme.secondaryTextColor)
                        }
                    }
                } else {
                    val groupedExpenses = filteredExpenses.sortedByDescending { it.date }.groupBy {
                        try {
                            val parser = SimpleDateFormat("yyyy-MM-dd", Locale.getDefault())
                            val date = parser.parse(it.date)
                            val formatter = SimpleDateFormat("yyyy. MMMM", Locale("hu", "HU"))
                            date?.let { d -> formatter.format(d) } ?: it.date
                        } catch (e: Exception) {
                            it.date
                        }
                    }

                    groupedExpenses.forEach { (month, expensesForMonth) ->
                        item {
                            Text(
                                text = month.replaceFirstChar { if (it.isLowerCase()) it.titlecase(Locale.getDefault()) else it.toString() },
                                color = appTheme.primary,
                                fontWeight = FontWeight.Bold,
                                fontSize = 14.sp,
                                modifier = Modifier.padding(top = 8.dp, bottom = 4.dp)
                            )
                        }

                        items(expensesForMonth) { expense ->
                            val catData = dynamicCategories.find { it.name.equals(expense.category, ignoreCase = true) }
                            val catColor = try {
                                if (catData != null) Color(android.graphics.Color.parseColor(catData.colorHex)) else Color.Gray
                            } catch (e: Exception) { Color.Gray }

                            Card(
                                modifier = Modifier.fillMaxWidth().padding(bottom = 8.dp),
                                colors = CardDefaults.cardColors(containerColor = appTheme.cardBackground),
                                shape = RoundedCornerShape(12.dp)
                            ) {
                                Row(
                                    modifier = Modifier.fillMaxWidth().padding(16.dp),
                                    horizontalArrangement = Arrangement.SpaceBetween,
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.weight(1f)) {
                                        Box(
                                            modifier = Modifier.size(40.dp).background(catColor.copy(alpha = 0.15f), RoundedCornerShape(10.dp)),
                                            contentAlignment = Alignment.Center
                                        ) {
                                            Icon(
                                                imageVector = if (expense.type == "income") Icons.Default.ArrowDownward else Icons.Default.ArrowUpward,
                                                contentDescription = null,
                                                tint = catColor
                                            )
                                        }
                                        Spacer(modifier = Modifier.width(12.dp))
                                        Column {
                                            Text(expense.description, color = appTheme.textColor, fontWeight = FontWeight.Bold, fontSize = 14.sp)
                                            Text(expense.category + " • " + expense.date, color = appTheme.secondaryTextColor, fontSize = 12.sp)
                                            if (!expense.notes.isNullOrBlank()) {
                                                Text(expense.notes, color = appTheme.secondaryTextColor, fontSize = 11.sp, maxLines = 1)
                                            }
                                        }
                                    }

                                    Row(verticalAlignment = Alignment.CenterVertically) {
                                        Text(
                                            text = if (expense.type == "income") "+${formatHuf(expense.amount)}" else "-${formatHuf(expense.amount)}",
                                            color = if (expense.type == "income") Color(0xFF10B981) else Color(0xFFF43F5E),
                                            fontWeight = FontWeight.Bold,
                                            fontSize = 15.sp
                                        )
                                        Spacer(modifier = Modifier.width(8.dp))
                                        IconButton(onClick = { transactionToDelete = expense }, modifier = Modifier.size(24.dp)) {
                                            Icon(Icons.Default.Delete, contentDescription = stringResource(R.string.delete), tint = Color(0xFFF43F5E), modifier = Modifier.size(16.dp))
                                        }
                                    }
                                }
                            }
                        }
                    }
                }

                item { Spacer(modifier = Modifier.height(80.dp)) }
            }
        }
        if (viewMode == "table") {
            // Table View
            val filteredExpensesTable = expenses.filter {
                val matchesSearch = it.description.contains(searchQuery, ignoreCase = true) ||
                                    it.category.contains(searchQuery, ignoreCase = true)
                val matchesType = when (typeFilter) {
                    incomeFilterName -> it.type == "income"
                    expenseFilterName -> it.type == "expense"
                    else -> true
                }
                matchesSearch && matchesType
            }

            val monthsSet = mutableSetOf<String>()
            val tableData = mutableMapOf<String, MutableMap<String, MutableList<ExpenseEntity>>>()

            dynamicCategories.forEach { cat ->
                tableData[cat.name] = mutableMapOf()
            }

            filteredExpensesTable.forEach { tx ->
                // Make sure we have yyyy-MM
                val monthStr = if (tx.date.length >= 7) tx.date.substring(0, 7) else tx.date
                monthsSet.add(monthStr)

                if (!tableData.containsKey(tx.category)) tableData[tx.category] = mutableMapOf()
                if (!tableData[tx.category]!!.containsKey(monthStr)) tableData[tx.category]!![monthStr] = mutableListOf()
                tableData[tx.category]!![monthStr]!!.add(tx)
            }

            val sortedMonths = monthsSet.sortedDescending()

            if (filteredExpensesTable.isEmpty()) {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    Text(stringResource(R.string.no_recent_transactions), color = appTheme.secondaryTextColor)
                }
            } else {
                Column(modifier = Modifier.fillMaxSize()) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .horizontalScroll(rememberScrollState())
                            .padding(vertical = 8.dp)
                    ) {
                        // Header
                        Column {
                            // Empty corner cell
                            Box(modifier = Modifier.size(width = 120.dp, height = 40.dp).border(1.dp, appTheme.outlineColor))

                            // Category rows
                            dynamicCategories.forEach { cat ->
                                Box(
                                    modifier = Modifier
                                        .size(width = 120.dp, height = 80.dp)
                                        .border(1.dp, appTheme.outlineColor)
                                        .background(appTheme.cardBackground)
                                        .padding(8.dp),
                                    contentAlignment = Alignment.CenterStart
                                ) {
                                    Text(cat.name, color = appTheme.textColor, fontSize = 12.sp, fontWeight = FontWeight.Bold, maxLines = 2)
                                }
                            }
                        }

                        // Month columns
                        sortedMonths.forEach { month ->
                            Column {
                                Box(
                                    modifier = Modifier
                                        .size(width = 160.dp, height = 40.dp)
                                        .border(1.dp, appTheme.outlineColor)
                                        .background(appTheme.cardBackground),
                                    contentAlignment = Alignment.Center
                                ) {
                                    Text(month, color = appTheme.primary, fontWeight = FontWeight.Bold)
                                }

                                dynamicCategories.forEach { cat ->
                                    val cellTxs = tableData[cat.name]?.get(month) ?: emptyList()
                                    Box(
                                        modifier = Modifier
                                            .size(width = 160.dp, height = 80.dp)
                                            .border(1.dp, appTheme.outlineColor)
                                            .clickable {
                                                val dateToPreFill = if (month == SimpleDateFormat("yyyy-MM", Locale.getDefault()).format(Date())) {
                                                    SimpleDateFormat("yyyy-MM-dd", Locale.getDefault()).format(Date())
                                                } else {
                                                    "$month-01"
                                                }
                                                prefillCategory = cat.name
                                                prefillDate = dateToPreFill
                                                showAddDialog = true
                                            }
                                            .padding(4.dp)
                                    ) {
                                        Column(
                                            modifier = Modifier
                                                .fillMaxSize()
                                                .verticalScroll(rememberScrollState())
                                        ) {
                                            cellTxs.forEach { tx ->
                                                val color = if (tx.type == "income") Color(0xFF10B981) else Color(0xFFF43F5E)
                                                Text(
                                                    text = "${tx.description}: ${if (tx.type == "income") "+" else "-"}${formatHuf(tx.amount)}",
                                                    color = color,
                                                    fontSize = 10.sp,
                                                    maxLines = 1,
                                                    modifier = Modifier.padding(vertical = 2.dp)
                                                )
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }"""

replace_block = """                // Transactions List
                if (viewMode == "list") {
                    val filteredExpenses = expenses.filter {
                        val matchesSearch = it.description.contains(searchQuery, ignoreCase = true) ||
                                            it.category.contains(searchQuery, ignoreCase = true)
                        val matchesType = when (typeFilter) {
                            incomeFilterName -> it.type == "income"
                            expenseFilterName -> it.type == "expense"
                            else -> true
                        }
                        matchesSearch && matchesType
                    }

                    if (filteredExpenses.isEmpty()) {
                        item {
                            Box(
                                modifier = Modifier.fillMaxWidth().padding(32.dp),
                                contentAlignment = Alignment.Center
                            ) {
                                Text(stringResource(R.string.no_recent_transactions), color = appTheme.secondaryTextColor)
                            }
                        }
                    } else {
                        val groupedExpenses = filteredExpenses.sortedByDescending { it.date }.groupBy {
                            try {
                                val parser = SimpleDateFormat("yyyy-MM-dd", Locale.getDefault())
                                val date = parser.parse(it.date)
                                val formatter = SimpleDateFormat("yyyy. MMMM", Locale("hu", "HU"))
                                date?.let { d -> formatter.format(d) } ?: it.date
                            } catch (e: Exception) {
                                it.date
                            }
                        }

                        groupedExpenses.forEach { (month, expensesForMonth) ->
                            item {
                                Text(
                                    text = month.replaceFirstChar { if (it.isLowerCase()) it.titlecase(Locale.getDefault()) else it.toString() },
                                    color = appTheme.primary,
                                    fontWeight = FontWeight.Bold,
                                    fontSize = 14.sp,
                                    modifier = Modifier.padding(top = 8.dp, bottom = 4.dp)
                                )
                            }

                            items(expensesForMonth) { expense ->
                                val catData = dynamicCategories.find { it.name.equals(expense.category, ignoreCase = true) }
                                val catColor = try {
                                    if (catData != null) Color(android.graphics.Color.parseColor(catData.colorHex)) else Color.Gray
                                } catch (e: Exception) { Color.Gray }

                                Card(
                                    modifier = Modifier.fillMaxWidth().padding(bottom = 8.dp),
                                    colors = CardDefaults.cardColors(containerColor = appTheme.cardBackground),
                                    shape = RoundedCornerShape(12.dp)
                                ) {
                                    Row(
                                        modifier = Modifier.fillMaxWidth().padding(16.dp),
                                        horizontalArrangement = Arrangement.SpaceBetween,
                                        verticalAlignment = Alignment.CenterVertically
                                    ) {
                                        Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.weight(1f)) {
                                            Box(
                                                modifier = Modifier.size(40.dp).background(catColor.copy(alpha = 0.15f), RoundedCornerShape(10.dp)),
                                                contentAlignment = Alignment.Center
                                            ) {
                                                Icon(
                                                    imageVector = if (expense.type == "income") Icons.Default.ArrowDownward else Icons.Default.ArrowUpward,
                                                    contentDescription = null,
                                                    tint = catColor
                                                )
                                            }
                                            Spacer(modifier = Modifier.width(12.dp))
                                            Column {
                                                Text(expense.description, color = appTheme.textColor, fontWeight = FontWeight.Bold, fontSize = 14.sp)
                                                Text(expense.category + " • " + expense.date, color = appTheme.secondaryTextColor, fontSize = 12.sp)
                                                if (!expense.notes.isNullOrBlank()) {
                                                    Text(expense.notes, color = appTheme.secondaryTextColor, fontSize = 11.sp, maxLines = 1)
                                                }
                                            }
                                        }

                                        Row(verticalAlignment = Alignment.CenterVertically) {
                                            Text(
                                                text = if (expense.type == "income") "+${formatHuf(expense.amount)}" else "-${formatHuf(expense.amount)}",
                                                color = if (expense.type == "income") Color(0xFF10B981) else Color(0xFFF43F5E),
                                                fontWeight = FontWeight.Bold,
                                                fontSize = 15.sp
                                            )
                                            Spacer(modifier = Modifier.width(8.dp))
                                            IconButton(onClick = { transactionToDelete = expense }, modifier = Modifier.size(24.dp)) {
                                                Icon(Icons.Default.Delete, contentDescription = stringResource(R.string.delete), tint = Color(0xFFF43F5E), modifier = Modifier.size(16.dp))
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                } else if (viewMode == "table") {
                    item {
                        // Table View
                        val filteredExpensesTable = expenses.filter {
                            val matchesSearch = it.description.contains(searchQuery, ignoreCase = true) ||
                                                it.category.contains(searchQuery, ignoreCase = true)
                            val matchesType = when (typeFilter) {
                                incomeFilterName -> it.type == "income"
                                expenseFilterName -> it.type == "expense"
                                else -> true
                            }
                            matchesSearch && matchesType
                        }

                        val monthsSet = mutableSetOf<String>()
                        val tableData = mutableMapOf<String, MutableMap<String, MutableList<ExpenseEntity>>>()

                        dynamicCategories.forEach { cat ->
                            tableData[cat.name] = mutableMapOf()
                        }

                        filteredExpensesTable.forEach { tx ->
                            // Make sure we have yyyy-MM
                            val monthStr = if (tx.date.length >= 7) tx.date.substring(0, 7) else tx.date
                            monthsSet.add(monthStr)

                            if (!tableData.containsKey(tx.category)) tableData[tx.category] = mutableMapOf()
                            if (!tableData[tx.category]!!.containsKey(monthStr)) tableData[tx.category]!![monthStr] = mutableListOf()
                            tableData[tx.category]!![monthStr]!!.add(tx)
                        }

                        val sortedMonths = monthsSet.sortedDescending()

                        if (filteredExpensesTable.isEmpty()) {
                            Box(modifier = Modifier.fillMaxWidth().padding(32.dp), contentAlignment = Alignment.Center) {
                                Text(stringResource(R.string.no_recent_transactions), color = appTheme.secondaryTextColor)
                            }
                        } else {
                            Column(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .background(appTheme.background)
                            ) {
                                Row(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(vertical = 8.dp)
                                ) {
                                    // Header
                                    Column(modifier = Modifier.weight(1f)) {
                                        // Empty corner cell
                                        Box(modifier = Modifier.fillMaxWidth().height(40.dp).border(1.dp, appTheme.outlineColor))

                                        // Category rows
                                        dynamicCategories.forEach { cat ->
                                            Box(
                                                modifier = Modifier
                                                    .fillMaxWidth().height(80.dp)
                                                    .border(1.dp, appTheme.outlineColor)
                                                    .background(appTheme.cardBackground)
                                                    .padding(8.dp),
                                                contentAlignment = Alignment.CenterStart
                                            ) {
                                                Text(cat.name, color = appTheme.textColor, fontSize = 12.sp, fontWeight = FontWeight.Bold, maxLines = 2)
                                            }
                                        }
                                    }

                                    // Month columns
                                    sortedMonths.forEach { month ->
                                        Column(modifier = Modifier.weight(1f)) {
                                            Box(
                                                modifier = Modifier
                                                    .fillMaxWidth().height(40.dp)
                                                    .border(1.dp, appTheme.outlineColor)
                                                    .background(appTheme.cardBackground),
                                                contentAlignment = Alignment.Center
                                            ) {
                                                Text(month, color = appTheme.primary, fontWeight = FontWeight.Bold, fontSize = 12.sp)
                                            }

                                            dynamicCategories.forEach { cat ->
                                                val cellTxs = tableData[cat.name]?.get(month) ?: emptyList()
                                                Box(
                                                    modifier = Modifier
                                                        .fillMaxWidth().height(80.dp)
                                                        .border(1.dp, appTheme.outlineColor)
                                                        .clickable {
                                                            val dateToPreFill = if (month == SimpleDateFormat("yyyy-MM", Locale.getDefault()).format(Date())) {
                                                                SimpleDateFormat("yyyy-MM-dd", Locale.getDefault()).format(Date())
                                                            } else {
                                                                "$month-01"
                                                            }
                                                            prefillCategory = cat.name
                                                            prefillDate = dateToPreFill
                                                            showAddDialog = true
                                                        }
                                                        .padding(4.dp)
                                                ) {
                                                    Column(
                                                        modifier = Modifier
                                                            .fillMaxSize()
                                                            .verticalScroll(rememberScrollState())
                                                    ) {
                                                        cellTxs.forEach { tx ->
                                                            val color = if (tx.type == "income") Color(0xFF10B981) else Color(0xFFF43F5E)
                                                            Text(
                                                                text = "${tx.description}: ${if (tx.type == "income") "+" else "-"}${formatHuf(tx.amount)}",
                                                                color = color,
                                                                fontSize = 10.sp,
                                                                maxLines = 1,
                                                                modifier = Modifier.padding(vertical = 2.dp)
                                                            )
                                                        }
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }

                item { Spacer(modifier = Modifier.height(80.dp)) }
            }
        }
    }"""

if search_block in content:
    content = content.replace(search_block, replace_block)
    with open("android/app/src/main/java/com/example/expensetracker/ui/ExpenseScreen.kt", "w") as f:
        f.write(content)
    print("Patched successfully!")
else:
    print("Search block not found.")
