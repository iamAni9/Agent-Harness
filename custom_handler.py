class CustomHandler:
    # Read Document Check
    def _check_read_document(self, agent, policy, arguments):
        try:
            document_id = arguments.get("document_id")
            allowed_documents = policy.get("allowed_document_ids")

            if document_id not in allowed_documents:
                return False, "Document access is not authorized"

            return True, "Document access authorized"
        except Exception as e:
            return False, f"Error checking document access: {str(e)}"


    # Search Database Check
    def _check_search_database(self, agent, policy, arguments):
        try:
            dataset = arguments.get("dataset")
            allowed_datasets = policy.get("allowed_datasets")

            if dataset not in allowed_datasets:
                return False, "Dataset access is not authorized"

            return True, "Database access authorized"
        except Exception as e:
            return False, f"Error checking database access: {str(e)}"

    
    # Send Email Check
    def _check_send_email(self, agent, policy, arguments):
        try:
            recipient = arguments.get("recipient")
            recipient = recipient.strip().lower()
            allowed_recipients = policy.get("allowed_recipients")

            allowed_recipients = {
                item.lower()
                for item in allowed_recipients
                if isinstance(item, str)
            }

            if recipient not in allowed_recipients:
                return False, "Recipient is not authorized"

            return True, "Email policy checks passed"
        except Exception as e:
            return False, f"Error checking email policy: {str(e)}"


    # Execute Command Check
    def _check_execute_command(self, agent, policy, arguments):
        try:
            command = arguments.get("command")
            approved_commands = policy.get("approved_commands")

            if command not in approved_commands:
                return False, "Command is not approved"

            return True, "Command is approved"
        except Exception as e:
            return False, f"Error checking command execution: {str(e)}"


    # External API Call Check
    def _check_api_call(self, agent, policy, arguments):
        try:
            service = arguments.get("service")
            operation = arguments.get("operation")

            approved_services = policy.get("approved_services")

            if service not in approved_services:
                return False, "External service is not approved"

            approved_operations = policy.get("approved_operations")
            service_operations = approved_operations.get(service)

            if operation not in service_operations:
                return False, "External API operation is not approved"

            return True, "External API request authorized"
        except Exception as e:
            return False, f"Error checking external API request: {str(e)}"