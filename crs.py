import uuid
from enum import Enum
from datetime import date
from collections import defaultdict

class VehicleType:
    TWO_WHEELER = "two_wheeler"
    FOUR_WHEELER = "four_wheeler"
    
class VehicleStatus(Enum):
    AVAILABLE = "available"
    BOOKED = "booked"
    MAINTAINANCE = "maintainance"

class VehicleException(Exception):
    pass

class VehicleNotFound(VehicleException):
    pass

class Vehicle:
    def __init__(self,number:str,v_type:VehicleType,daily_rent_cost:float,status:VehicleStatus):
        self.id = uuid.uuid4()
        self.number = number
        self.v_type = v_type
        self.daily_rent_cost = daily_rent_cost
        self.status = status
        
class VehicleRepository:
    def __init__(self):
        self.vehicles:Dict[str,Vehicle] = {}
    
    def save(self,vehicle:Vehicle):
        self.vehicles[vehicle.id] = vehicle
        
    def delete(self,vehicle_id:str):
        if vehicle_id not in self.vehicles:
            raise ValueError(f"Vehicle with id : {vehicle_id} does not exist")
        del self.vehicles[vehicle_id]
        
    def get_vehicle(self,id:str)->Vehicle:
        if id not in self.vehicles:
            raise VehicleNotFound(f"Vehicle of id:{id} not found.")
        return self.vehicles[id]
        
    def set_status(self,vehicle_id,status):
        vehicle = self.get_vehicle(vehicle_id)
        vehicle.status = status
        self.vehicles[vehicle_id] = vehicle
        

class ReservationType(Enum):
    DAILY = "daily"
    HOURLY = "hourly"
    
class ReservationStatus(Enum):
    SCHEDULED = "scheduled"
    IN_USE = "in_use"
    RESERVED = "reserved"
    CANCELLED = "cancelled"
    
class User:
    def __init__(self, name:str, license:str):
        self.id = uuid.uuid4()
        self.name = name
        self.license_num = license_num

class Reservation:
    def __init__(self, id,vehicle_id:str,user_id:str,from_date:date,to_date:date,reservation_type:ReservationType):
        self.id = id
        self.vehicle_id = vehicle_id
        self.user_id = u_id
        self.from_date = from_date
        self.to_date = to_date
        self.reservation_type = reservation_type
        self.reservation_status = ReservationStatus.SCHEDULED
        
    
    def nonoverlap(self,other:"Reservation"):
        return self.from_date >= other.to_date or self.to_date <= other.from_date
    

        
class ReservationRepository:
    def __init__(self):
        self.reservations_id_map:Dict[str,Reservation] = {}
        
    def save(self,reservation:Reservation):
        self.reservations_id_map[reservation.id] = reservation
        
    def delete(self,id:str):
        if id not in self.reservations_id_map:
            raise ValueError(f"No reservation found for id:{id}")
            
        reservation = self.reservations_id_map[id]
        del self.reservations_id_map[id]
        
    def get_reservation(self, id:str):
        if id not in self.reservations_id_map:
            raise ValueError(f"No reservation found for id:{id}")
        return self.reservations_id_map[id]
    
    def get_reservation_id(self):
        return uuid.uuid4()
        
    def set_status(self,r_id,status):
        r = self.get_reservation_id(r_id)
        r.status = status
        self.reservations_id_map[r_id] = r
        
    def remove(self,r_id):
        if r_id not in self.reservations_id_map:
            raise ValueError(f"Reservation with {id} does not exists.")
        del self.reservations_id_map[r_id]
        
    
class ReservationManager:
    def __init__(self,repository:ReservationRepository,reservation_factory:ReservationFactory,vehicle_inventory:"VehicleInventoryManager"):
        self.reservation_repo = repository
        self.reservation_factory = reservation_factory
        self.vehicle_inventory = vehicle_inventory
        
    def create_reservation(self,vehicle_id, user_id, from_date, to_date,reservation_type:ReservationType):
        reservation_id = self.reservation_repo.get_reservation_id()
        reserved = self.vehicle_inventory.reserve_vehicle(vehicle_id, reservation_id,from_date, to_date)
        reservation = Reservation(reservation_id,vehicle_id,user_id,from_date, to_date,reservation_type)
        self.reservation_repo.save(reservation)
        return reservation
        
    def cancel_reservation(self,r_id):
        reservation = self.reservation_repo.get_reservation(r_id)
        self.reservation_repo.set_status(r_id,ReservationStatus.CANCELLED)
        self.inventory_manager.release_vehicle(reservation.vehicle_id,r_id)
        self.reservation_repo.remove(r_id)
    
    def start_trip(self,r_id):
        self.reservation_repo.set_status(r_id,ReservationStatus.IN_USE)
        
    def submit_vehicle(self, r_id):
        self.reservation_repo.set_status(r_id,ReservationStatus.COMPLETED)
        reservation = self.reservation_repo.get_reservation(r_id)
        self.inventory_manager.release_vehicle(reservation.vehicle_id,r_id)
        
    def remove_reservation(self,r_id):
        self.reservation_repo.remove(r_id)
        
    
class VehicleInventoryManager:
    def __init__(self, vehicle_repo:VehicleRepository,reservation_repo:ReservationRepository):
        self.vehicle_repo = vehicle_repo
        self.reservation_repo = reservation_repo
        self.vehicle_bookings:Dict[str,List[str]] = defaultdict(list)
    
    @staticmethod
    def nonoverlap(booked_from, booked_to, to_be_booked_from, to_be_booked_to):
        return booked_from >= to_be_booked_to or booked_to <= to_be_booked_from
        
    def is_available(self, vehicle_id, from_date:date, to_date:date):
        vehicle = self.vehicle_repo.get_vehicle(vehicle_id)
        from_date = date.fromisoformat(from_date)
        to_date = date.fromisoformat(to_date)
        
        if from_date > to_date:
            raise ValueError(f"From date:{data[from_date]} cannot be greater than To date:{data[to_date]}.")
        
        if vehicle_id not in self.vehicle_bookings:
            return True
            
        reservation_ids = self.vehicle_bookings[vehicle_id]
        for r_id in reservation_ids:
            reservation = self.reservation_repo.get_reservation(r_id)
            if not nonoverlap(reservation.from_date,reservation.to_date, from_date, to_date):
                raise ValueError(f"Vehicle already booked from {from_date} to {to_date}")
        return True
        
    def reserve_vehicle(self,vehicle_id,reservation_id,from_date,to_date):
        available = self.is_available(vehicle_id, from_date, to_date)
        if available:
            self.vehicle_bookings[vehicle_id].append(reservation_id)
        self.vehicle_repo.get_vehicle(vehicle_id).set_status(VehicleStatus.BOOKED)
        return True
    
    
    def release_vehicle(self,vehicle_id, reservation_id):
        if vehicle_id in self.vehicle_bookings and self.vehicle_bookings[vehicle_id]:
            self.vehicle_bookings[vehicle_id].remove(reservation_id)
        still_bookings = self.vehicle_bookings[vehicle_id]
        if not still_bookings:
            self.reservation_repo.get_vehicle(vehicle_id).set_status(VehicleStatus.AVAILABLE)
            
    def get_available_vehicle(self,vehicle_type, from_date, to_date):
        pass
    
    def add_vehicle(self,vehicle:Vehicle):
        self.vehicle_repo.save(vehicle)
    
    def get_vehicle(self,vehicle_id):
        self.vehicle_repo.get_vehicle(vehicle_id)
        
        

class Bill:
    def __init__(self,r_id, bill_amount):
        self.id = uuid.uuid4()
        self.reservation_id = r_id
        self.amount = bill_amount
        self.is_paid = False
        
    
    def get_bill_id(self):
        return self.id
    
    def get_reservation_id(self):
        return self.reservation_id
        
    def get_bill_amount(self):
        return self.amount
    
    def set_bill_status(self,status):
        self.is_paid = status
        
class BillingStrategy(ABC):
    
    @abstractmethod
    def generate_bill(self,r_id):
        pass
    
class DailyBillingStrategy(BillingStrategy):
    def __init__(self, vehicle_inventory_mgr:VehicleInventoryManager):
        self.vehicle_inventory_mgr = vehicle_inventory_mgr
    
    def generate_bill(self,r_id):
        reservation = self.vehicle_inventory_mgr.reservation_repo.get_reservation(r_id)
        days = reservation.to_date - reservation.from_date
        vehicle = self.vehicle_inventory_mgr.get_vehicle(reservation.vehicle_id)
        total = days*vehicle.daily_rent_cost
        return Bill(r_id,total)
        
class HourlyBillingStrategy(BillingStrategy):
    def __init__(self, vehicle_inventory_mgr:VehicleInventoryManager):
        self.vehicle_inventory_mgr = vehicle_inventory_mgr
        
    def generate_bill(self,r_id):
        reservation = self.vehicle_inventory_mgr.reservation_repo.get_reservation(r_id)
        days = (reservation.to_date - reservation.from_date)*24
        vehicle = self.vehicle_inventory_mgr.get_vehicle(reservation.vehicle_id)
        total = days*vehicle.daily_rent_cost
        return Bill(r_id,total)
        
class BillManager:
    def __init__(self,billing_strategy:BillingStrategy):
        self.billing_strategy = billing_strategy
        self.bills:Dict[str,Bill] = {}
        
    def generate_bill(self,r_id):
        bill = self.billing_strategy.generate_bill(r_id)
        self.bills[bill.get_bill_id()] = bill
        
    def set_billing_strategy(self,b_strategy:BillingStrategy):
        self.billing_strategy = b_strategy
        
    def get_bill(self,id):
        if id not in self.bills:
            raise ValueError(f"Bill not found")
        return self.bills[id]
        
class PaymentMode(Enum):
    CASH="cash"
    ONLINE="online"
    UPI="upi"
    
class Payment:
    def __init__(self,bill_id, amount, payment_mode:PaymentMode,payment_date:date):
        self.id = uuid.uuid4()
        self.bill_id = bill_id
        self.amount = amount
        self.payment_mode = payment_mode
        self.payment_date = payment_date
        
    
class PaymentStrategy(ABC):
    
    @abstractmethod
    def make_payment(self,amount,bill:Bill):
        pass
    
class UPIStrategy(PaymentStrategy):
    
    def make_payment(self,amount,bill:Bill):
        bill.set_bill_status(True)
        return Payment(bill.id,amount,PaymentMode.UPI,date.now())
        

class CashStrategy(PaymentStrategy):
    
    def make_payment(self,amount,bill:Bill):
        bill.set_bill_status(True)
        return Payment(bill.id,amount,PaymentMode.CASH,date.now())

class PaymentManager:
    def __init__(self, payment_strategy:PaymentStrategy):
        self.payment_strategy = payment_strategy
        self.payments:Dict[str,Payment] = {}
        
    def process_payment(self,amount, bill):
        payment = self.payment_strategy.make_payment(amount, bill)
        self.payments[payment.id] = payment
        
    def set_payment_strategy(self,payment_strategy:PaymentStrategy):
        self.payment_strategy = payment_strategy
        
    def get_payment_for_bill(self,bill_id):
        return [p for p in self.payments.values() if p.bill_id == bill_id]
        
    def get_payment(self, payment_id):
        if payment_id not in self.payment:
            raise ValueError(f"Payment for {payment_id} not found")
        return self.payments[payment_id]
      
class Location:
    def __init__(self, address_line,city,state,pin,country):
        self.id = uuid.uuid4()
        self.address_line = address_line
        self.city = city
        self.state = state
        self.pin = pin
        self.country = country
        
class Store:
    def __init__(self,location:Location,inventory_mgr:VehicleInventoryManager, reservation_mgr:ReservationManager,payment_mgr:PaymentManager,bill_mgr:BillManager):
        self.location = location
        self.inventory_mgr = inventory_mgr
        self.reservation_mgr = reservation_mgr
        self.payment_mgr = payment_mgr
        self.bill_mgr = bill_mgr
        
    
    def get_available_vehicles(self,vehicle_type, from_date, to_date):
        return self.inventory_mgr.get_available_vehicle(vehicle_type, from_date, to_date)
        
    def create_reservation(self,vehicle_id, user_id, from_date, to_date,reservation_type):
        return self.reservation_mgr.create_reservation(vehicle_id, user_id, from_date, to_date,reservation_type)
        
    def cancel_reservation(self,reservation_id):
        self.reservation_mgr.cancel_reservation(reservation_id)
        
    def start_trip(self,r_id):
        self.reservation_mgr.start_trip(r_id)
        
    def submit_vehicle(self,r_id):
        self.reservation_mgr.submit_vehicle(r_id)
        
    def generate_bill(self,r_id,billing_strategy):
        self.bill_mgr.set_billing_strategy(billing_strategy)
        return self.bill_mgr.generate_bill(r_id)
        
    def process_payment(self,amount,bill,payment_strategy):
        self.payment_mgr.set_payment_strategy(payment_strategy)
        payment = self.payment_mgr.process_payment(amount,bill)
        self.reservation_mgr.remove_reservation(bill.reservation_id)
        return payment
        
class VehicleRentalSystem:
    def __init__(self):
        self.users:List[User] = []
        self.store:List[Store] = []
        
    def add_user(self,user):
        self.users.append(user)
        
    def add_store(self, store):
        self.stores.append(store)
        
    def get_user(self,user_id):
        for user in self.users:
            if user.id == user_id:
                return user
        return None
        
    def get_store(self, store_id):
        for store in self.stores:
            if store.id == store_id:
                return store
        return None
        
    def remove_user(self, user):
        self.users.remove(user)
        
    def remove_store(self,store):
        self.stores.remove(store)

    
if __name__ == "__main":
    pass

