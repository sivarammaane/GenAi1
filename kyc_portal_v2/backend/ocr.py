def extract_data(doc_type):
    if doc_type == "ID Proof":
        return {"name": "John Doe", "id": "ID123456"}
    if doc_type == "Address Proof":
        return {"name": "John Doe", "id": "ADDR98765"}
    return {"name": "John Doe", "id": "PHOTO_OK"}
