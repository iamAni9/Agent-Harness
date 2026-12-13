def read_document(document_id):
    return {
        "status": True,
        "message": f"Document read: {document_id}",
        "data": "This is the content of the document."
    }