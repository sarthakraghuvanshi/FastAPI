from fastapi import APIRouter, HTTPException
from Models.todos import Todo
from schemas.schemas import list_schema, individual_schema
from bson import ObjectId
from Config.database import collection


router = APIRouter()

@router.get("/todos")
async def get_all_todos():
    todos_list = list_schema(collection.find())
    return  todos_list

@router.post("/todos")
async def create_todo(todo: Todo):
  
    result = collection.insert_one(dict(todo))
    new_todo = individual_schema(collection.find_one({"_id": result.inserted_id}))
    return new_todo



@router.put("/todos/{id}")
async def update_todo(id: str, todo: Todo):
    # Attempt to update the document
    result = collection.find_one_and_update({"_id": ObjectId(id)}, {"$set": dict(todo)})
    if result:
        updated_todo = individual_schema(collection.find_one({"_id": ObjectId(id)}))
        return updated_todo
    else:
        raise HTTPException(status_code=404, detail="Todo not found")



@router.delete("/todos/{id}")
async def delete_todo(id: str):
    result = collection.delete_one({"_id": ObjectId(id)})
    if result.deleted_count == 1:
        return {"message": "Todo deleted successfully"}
    else:
        raise HTTPException(status_code=404, detail="Todo not found")
 


