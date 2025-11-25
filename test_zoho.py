from app.services.zoho_integration import create_zoho_task

task_data = {
    "title": "Test FINAL Payload",
    "description": "If this works, task creation is solved forever.",
    "priority": "High"
}

try:
    result = create_zoho_task(task_data)
    print("\n✔ TASK CREATED")
    print(result)
except Exception as e:
    print("\n❌ ERROR")
    print(e)
