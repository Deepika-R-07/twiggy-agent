from pydantic import BaseModel,Field
class RegisterRequest(BaseModel):
 email:str; password:str=Field(min_length=4); city:str="Chennai"; diet:str="any"; allergens:list[str]=[]; budget:float=2000
class LoginRequest(BaseModel): email:str; password:str
class CartAddRequest(BaseModel): dish_id:str; quantity:int=Field(ge=1,le=50)
class CartUpdateRequest(BaseModel): dish_id:str; quantity:int=Field(ge=1,le=50)
class OrderPreviewRequest(BaseModel): address:str="Address not supplied"; budget:float|None=None
class OrderConfirmRequest(BaseModel): confirmation_id:str
