from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from src.services.crm import MockCRM
from src.infrastructure.models import User, Lead
from sqlalchemy.ext.asyncio import AsyncSession

router = Router()
crm = MockCRM()

class LeadState(StatesGroup):
    waiting_for_name = State()
    waiting_for_phone = State()

@router.message(Command("create_lead"))
async def cmd_create_lead(message: types.Message, state: FSMContext):
    await message.answer("Please enter your name:")
    await state.set_state(LeadState.waiting_for_name)

@router.message(LeadState.waiting_for_name)
async def process_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Please enter your phone number:")
    await state.set_state(LeadState.waiting_for_phone)

@router.message(LeadState.waiting_for_phone)
async def process_phone(message: types.Message, state: FSMContext, user: User, db_session: AsyncSession):
    data = await state.get_data()
    name = data["name"]
    phone = message.text
    
    crm_id = await crm.create_lead(name, phone, f"User {user.id}")
    
    lead = Lead(user_id=user.id, crm_id=crm_id, data=f"Name: {name}, Phone: {phone}")
    db_session.add(lead)
    await db_session.commit()
    
    await message.answer(f"Lead created successfully! CRM ID: {crm_id}")
    await state.clear()
