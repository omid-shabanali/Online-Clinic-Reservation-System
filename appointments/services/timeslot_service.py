from appointments.models import TimeSlot

def lock_slot(slot: TimeSlot):
    slot.lockSlot()

def unlock_slot(slot: TimeSlot):
    slot.unlockSlot()
