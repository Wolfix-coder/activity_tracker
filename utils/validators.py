
ALLOWED_TABLES = {
    'sessions': ['id', 'date', 'app_name', 'start_time', 'end_time', 'duration_seconds'],
    'categories': ['app_name', 'display_name', 'category_type']

}

def _validate_table_column(table: str, column: str):
        if table not in ALLOWED_TABLES:
            raise ValueError(f"❌ Таблиця '{table}' не дозволена")
        
        if column not in ALLOWED_TABLES[table]:
            raise ValueError(f"❌ Колонка '{column}' не існує в таблиці '{table}'")