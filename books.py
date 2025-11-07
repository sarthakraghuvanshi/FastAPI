from fastapi import FastAPI , HTTPException, Depends
from pydantic import BaseModel, Field
from uuid import UUID

import model
from database import engine , SessionLocal
from sqlalchemy.orm import Session


app = FastAPI()
model.Base.metadata.create_all(bind=engine)

def get_db():
    try:
        db = SessionLocal()
        yield db
    finally:
        db.close()


class Book(BaseModel):
    
    title: str = Field(min_length=1,max_length=100, description="The title of the book") 
    auther: str = Field(min_length=1, max_length=100, description="The author of the book")
    description: str = Field(min_length=1, max_length=500, description="A brief description of the book")
    rating: float = Field(gt=0, lt=5, description="The rating of the book between 0 and 5")   



Books= []

@app.get("/")
def get_books(db: Session = Depends(get_db)):
    return db.query(model.Book).all()


@app.post("/")
def get_books(book : Book , db: Session = Depends(get_db)):
    
    book_model = model.Book();
    book_model.title = book.title
    book_model.author = book.auther
    book_model.description = book.description   
    book_model.rating = book.rating 
    db.add(book_model)
    db.commit()
    
    return book_model

@app.put("/{book_id}")
def update_book(book_id: int, updated_book: Book ,db: Session = Depends(get_db)):
    existing_book = find_book(book_id,db)
    if  existing_book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    update_book_data(existing_book ,updated_book , db)
    return existing_book


# ...existing code...
@app.delete("/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):
    existing_book = find_book(book_id, db)
    if not existing_book:
        raise HTTPException(status_code=404, detail="Book not found")
    db.delete(existing_book)
    db.commit()
    return {"detail": "Book deleted successfully"}
# ...existing code...



def update_book_data(existing_book: Book, updated_book: Book, db: Session):
    existing_book.title = updated_book.title
    existing_book.description = updated_book.description
    existing_book.rating = updated_book.rating
    existing_book.author = updated_book.auther
    db.add(existing_book)
    db.commit()

    return existing_book


def find_book(book_id: int, db: Session):
    return db.query(model.Book).filter(model.Book.id == book_id).first()

