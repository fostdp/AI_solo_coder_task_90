from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
import json

db = SQLAlchemy()

class Merchant(db.Model):
    __tablename__ = 'merchants'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    address = db.Column(db.String(200))
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    menu_items = db.relationship('MenuItem', backref='merchant', lazy=True, cascade='all, delete-orphan')
    group_orders = db.relationship('GroupOrder', backref='merchant', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'phone': self.phone,
            'address': self.address,
            'description': self.description
        }

class MenuItem(db.Model):
    __tablename__ = 'menu_items'
    
    id = db.Column(db.Integer, primary_key=True)
    merchant_id = db.Column(db.Integer, db.ForeignKey('merchants.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(50))
    image_url = db.Column(db.String(500))
    available = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    order_items = db.relationship('OrderItem', backref='menu_item', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'merchant_id': self.merchant_id,
            'name': self.name,
            'price': self.price,
            'description': self.description,
            'category': self.category,
            'image_url': self.image_url,
            'available': self.available
        }

class MenuTemplate(db.Model):
    __tablename__ = 'menu_templates'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    merchant_id = db.Column(db.Integer, db.ForeignKey('merchants.id'))
    items_json = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    used_count = db.Column(db.Integer, default=0)
    
    merchant = db.relationship('Merchant', backref='templates')
    
    def set_items(self, items):
        self.items_json = json.dumps(items, ensure_ascii=False)
    
    def get_items(self):
        return json.loads(self.items_json) if self.items_json else []
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'merchant_id': self.merchant_id,
            'items': self.get_items(),
            'used_count': self.used_count,
            'created_at': self.created_at.isoformat(),
            'merchant': self.merchant.to_dict() if self.merchant else None
        }

class OrderBatch(db.Model):
    __tablename__ = 'order_batches'
    
    id = db.Column(db.Integer, primary_key=True)
    share_code = db.Column(db.String(20), unique=True, nullable=False)
    initiator_name = db.Column(db.String(50), nullable=False)
    initiator_phone = db.Column(db.String(20))
    status = db.Column(db.String(20), default='active')
    expires_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    group_orders = db.relationship('GroupOrder', backref='batch', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'share_code': self.share_code,
            'initiator_name': self.initiator_name,
            'initiator_phone': self.initiator_phone,
            'status': self.status,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'created_at': self.created_at.isoformat()
        }

class GroupOrder(db.Model):
    __tablename__ = 'group_orders'
    
    id = db.Column(db.Integer, primary_key=True)
    merchant_id = db.Column(db.Integer, db.ForeignKey('merchants.id'), nullable=False)
    batch_id = db.Column(db.Integer, db.ForeignKey('order_batches.id'))
    share_code = db.Column(db.String(20), unique=True, nullable=False)
    initiator_name = db.Column(db.String(50), nullable=False)
    initiator_phone = db.Column(db.String(20))
    status = db.Column(db.String(20), default='active')
    expires_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    participants = db.relationship('Participant', backref='group_order', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'merchant_id': self.merchant_id,
            'batch_id': self.batch_id,
            'share_code': self.share_code,
            'initiator_name': self.initiator_name,
            'initiator_phone': self.initiator_phone,
            'status': self.status,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'created_at': self.created_at.isoformat(),
            'merchant': self.merchant.to_dict() if self.merchant else None
        }

class Participant(db.Model):
    __tablename__ = 'participants'
    
    id = db.Column(db.Integer, primary_key=True)
    group_order_id = db.Column(db.Integer, db.ForeignKey('group_orders.id'), nullable=False)
    name = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(20))
    note = db.Column(db.Text)
    paid = db.Column(db.Boolean, default=False)
    paid_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    order_items = db.relationship('OrderItem', backref='participant', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'group_order_id': self.group_order_id,
            'name': self.name,
            'phone': self.phone,
            'note': self.note,
            'paid': self.paid,
            'paid_at': self.paid_at.isoformat() if self.paid_at else None,
            'created_at': self.created_at.isoformat()
        }

class OrderItem(db.Model):
    __tablename__ = 'order_items'
    
    id = db.Column(db.Integer, primary_key=True)
    participant_id = db.Column(db.Integer, db.ForeignKey('participants.id'), nullable=False)
    menu_item_id = db.Column(db.Integer, db.ForeignKey('menu_items.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    price_at_time = db.Column(db.Float, nullable=False)
    note = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'participant_id': self.participant_id,
            'menu_item_id': self.menu_item_id,
            'quantity': self.quantity,
            'price_at_time': self.price_at_time,
            'note': self.note,
            'menu_item': self.menu_item.to_dict() if self.menu_item else None
        }
