import os
import secrets
import string
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from models import db, Merchant, MenuItem, GroupOrder, Participant, OrderItem, MenuTemplate, OrderBatch

app = Flask(__name__)
CORS(app)

basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'order_share.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'dev-secret-key-12345'

db.init_app(app)

def generate_share_code(length=6):
    chars = string.ascii_uppercase + string.digits
    return ''.join(secrets.choice(chars) for _ in range(length))

def init_db():
    with app.app_context():
        db.create_all()
        
        if Merchant.query.count() == 0:
            sample_merchants = [
                {
                    'name': '喜茶',
                    'phone': '400-123-4567',
                    'address': '广州市天河区',
                    'description': '网红奶茶店'
                },
                {
                    'name': '蜜雪冰城',
                    'phone': '400-999-8888',
                    'address': '广州市越秀区',
                    'description': '平价奶茶'
                },
                {
                    'name': '奈雪的茶',
                    'phone': '400-777-6666',
                    'address': '广州市海珠区',
                    'description': '高端茶饮'
                },
                {
                    'name': '肯德基',
                    'phone': '400-882-3823',
                    'address': '广州市',
                    'description': '炸鸡汉堡'
                },
                {
                    'name': '麦当劳',
                    'phone': '400-851-7517',
                    'address': '广州市',
                    'description': '薯条炸鸡'
                }
            ]
            
            sample_menu = {
                '喜茶': [
                    {'name': '多肉葡萄', 'price': 29.0, 'category': '果茶', 'description': '新鲜葡萄，芝士奶盖'},
                    {'name': '芝芝莓莓', 'price': 30.0, 'category': '果茶', 'description': '新鲜草莓，芝士奶盖'},
                    {'name': '波波茶', 'price': 25.0, 'category': '奶茶', 'description': '黑糖波波，香浓奶茶'},
                    {'name': '多肉芒芒', 'price': 28.0, 'category': '果茶', 'description': '新鲜芒果，果肉多多'},
                    {'name': '柠檬茶', 'price': 18.0, 'category': '果茶', 'description': '清新柠檬，解腻首选'}
                ],
                '蜜雪冰城': [
                    {'name': '珍珠奶茶', 'price': 8.0, 'category': '奶茶', 'description': '经典珍珠奶茶'},
                    {'name': '圣代', 'price': 6.0, 'category': '冰淇淋', 'description': '巧克力/草莓口味'},
                    {'name': '柠檬蜜雪', 'price': 5.0, 'category': '果茶', 'description': '清新柠檬茶'},
                    {'name': '奥利奥圣代', 'price': 8.0, 'category': '冰淇淋', 'description': '奥利奥碎+圣代'},
                    {'name': '摩天脆脆', 'price': 4.0, 'category': '冰淇淋', 'description': '脆皮甜筒'}
                ],
                '奈雪的茶': [
                    {'name': '霸气橙子', 'price': 25.0, 'category': '果茶', 'description': '新鲜橙子，霸气十足'},
                    {'name': '草莓魔法棒', 'price': 28.0, 'category': '欧包', 'description': '草莓奶油夹心'},
                    {'name': '芝士阿里山初露', 'price': 28.0, 'category': '茶饮', 'description': '高山绿茶，芝士奶盖'},
                    {'name': '芒果魔法棒', 'price': 28.0, 'category': '欧包', 'description': '芒果奶油夹心'},
                    {'name': '霸气杨梅', 'price': 32.0, 'category': '果茶', 'description': '当季杨梅，酸甜可口'}
                ],
                '肯德基': [
                    {'name': '香辣鸡腿堡', 'price': 22.0, 'category': '汉堡', 'description': '经典香辣鸡腿堡'},
                    {'name': '奥尔良烤鸡腿堡', 'price': 24.0, 'category': '汉堡', 'description': '新奥尔良风味'},
                    {'name': '吮指原味鸡', 'price': 14.0, 'category': '炸鸡', 'description': '经典原味鸡'},
                    {'name': '葡式蛋挞', 'price': 9.0, 'category': '甜点', 'description': '香甜蛋挞'},
                    {'name': '上校鸡块', 'price': 12.0, 'category': '小食', 'description': '金黄酥脆'}
                ],
                '麦当劳': [
                    {'name': '麦辣鸡腿堡', 'price': 20.0, 'category': '汉堡', 'description': '麦辣风味'},
                    {'name': '巨无霸', 'price': 25.0, 'category': '汉堡', 'description': '双层牛肉堡'},
                    {'name': '薯条（大）', 'price': 12.0, 'category': '小食', 'description': '金黄酥脆'},
                    {'name': '麦旋风', 'price': 14.0, 'category': '冰淇淋', 'description': '奥利奥风味'},
                    {'name': '板烧鸡腿堡', 'price': 23.0, 'category': '汉堡', 'description': '铁板烤制'}
                ]
            }
            
            for m_data in sample_merchants:
                merchant = Merchant(**m_data)
                db.session.add(merchant)
                db.session.flush()
                
                for item_data in sample_menu.get(m_data['name'], []):
                    menu_item = MenuItem(merchant_id=merchant.id, **item_data)
                    db.session.add(menu_item)
            
            db.session.commit()
            print('数据库初始化完成，已添加示例商家和菜单')

@app.route('/')
@app.route('/join/<share_code>')
def index(share_code=None):
    return render_template('index.html')

@app.route('/api/merchants', methods=['GET'])
def get_merchants():
    merchants = Merchant.query.all()
    return jsonify([m.to_dict() for m in merchants])

@app.route('/api/merchants/<int:merchant_id>', methods=['GET'])
def get_merchant(merchant_id):
    merchant = Merchant.query.get_or_404(merchant_id)
    return jsonify(merchant.to_dict())

@app.route('/api/merchants/<int:merchant_id>/menu', methods=['GET'])
def get_merchant_menu(merchant_id):
    merchant = Merchant.query.get_or_404(merchant_id)
    menu_items = MenuItem.query.filter_by(merchant_id=merchant_id, available=True).all()
    
    categories = {}
    for item in menu_items:
        cat = item.category or '其他'
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(item.to_dict())
    
    return jsonify({
        'merchant': merchant.to_dict(),
        'menu': categories
    })

@app.route('/api/templates', methods=['GET'])
def get_templates():
    merchant_id = request.args.get('merchant_id')
    query = MenuTemplate.query
    
    if merchant_id:
        query = query.filter_by(merchant_id=int(merchant_id))
    
    templates = query.order_by(MenuTemplate.used_count.desc(), MenuTemplate.created_at.desc()).all()
    return jsonify([t.to_dict() for t in templates])

@app.route('/api/templates', methods=['POST'])
def create_template():
    data = request.json
    
    template = MenuTemplate(
        name=data.get('name', '未命名模板'),
        merchant_id=data.get('merchant_id')
    )
    template.set_items(data.get('items', []))
    
    db.session.add(template)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'template': template.to_dict()
    })

@app.route('/api/templates/<int:template_id>/use', methods=['POST'])
def use_template(template_id):
    template = MenuTemplate.query.get_or_404(template_id)
    template.used_count += 1
    db.session.commit()
    
    return jsonify({
        'success': True,
        'template': template.to_dict()
    })

@app.route('/api/templates/<int:template_id>', methods=['DELETE'])
def delete_template(template_id):
    template = MenuTemplate.query.get_or_404(template_id)
    
    try:
        db.session.delete(template)
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/group-orders', methods=['POST'])
def create_group_order():
    data = request.json
    
    merchant = Merchant.query.get_or_404(data.get('merchant_id'))
    
    share_code = generate_share_code()
    while GroupOrder.query.filter_by(share_code=share_code).first():
        share_code = generate_share_code()
    
    expires_hours = data.get('expires_hours', 2)
    expires_at = datetime.utcnow() + timedelta(hours=expires_hours)
    
    group_order = GroupOrder(
        merchant_id=merchant.id,
        batch_id=data.get('batch_id'),
        share_code=share_code,
        initiator_name=data.get('initiator_name'),
        initiator_phone=data.get('initiator_phone'),
        expires_at=expires_at
    )
    
    db.session.add(group_order)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'group_order': group_order.to_dict(),
        'share_link': f'/join/{share_code}'
    })

@app.route('/api/group-orders/<share_code>', methods=['GET'])
def get_group_order(share_code):
    group_order = GroupOrder.query.filter_by(share_code=share_code).first_or_404()
    
    if group_order.expires_at and datetime.utcnow() > group_order.expires_at:
        group_order.status = 'expired'
        db.session.commit()
    
    return jsonify(group_order.to_dict())

@app.route('/api/group-orders/<share_code>/summary', methods=['GET'])
def get_group_order_summary(share_code):
    group_order = GroupOrder.query.filter_by(share_code=share_code).first_or_404()
    
    participants = Participant.query.filter_by(group_order_id=group_order.id).all()
    
    participant_summary = []
    menu_summary = {}
    
    paid_count = 0
    unpaid_count = 0
    
    for p in participants:
        order_items = OrderItem.query.filter_by(participant_id=p.id).all()
        p_total = sum(item.price_at_time * item.quantity for item in order_items)
        
        if p.paid:
            paid_count += 1
        else:
            unpaid_count += 1
        
        items_list = []
        for item in order_items:
            menu_item = MenuItem.query.get(item.menu_item_id)
            item_name = menu_item.name if menu_item else 'Unknown'
            
            items_list.append({
                'id': item.id,
                'menu_item_id': item.menu_item_id,
                'name': item_name,
                'quantity': item.quantity,
                'price_at_time': item.price_at_time,
                'subtotal': item.price_at_time * item.quantity,
                'note': item.note
            })
            
            if item.menu_item_id not in menu_summary:
                menu_summary[item.menu_item_id] = {
                    'menu_item_id': item.menu_item_id,
                    'name': item_name,
                    'price': item.price_at_time,
                    'total_quantity': 0,
                    'participants': []
                }
            
            menu_summary[item.menu_item_id]['total_quantity'] += item.quantity
            if p.name not in menu_summary[item.menu_item_id]['participants']:
                menu_summary[item.menu_item_id]['participants'].append(p.name)
        
        participant_summary.append({
            'participant': p.to_dict(),
            'items': items_list,
            'total': p_total
        })
    
    grand_total = sum(p['total'] for p in participant_summary)
    menu_summary_list = sorted(menu_summary.values(), key=lambda x: x['total_quantity'], reverse=True)
    
    return jsonify({
        'group_order': group_order.to_dict(),
        'participants': participant_summary,
        'menu_summary': menu_summary_list,
        'grand_total': grand_total,
        'participant_count': len(participants),
        'paid_count': paid_count,
        'unpaid_count': unpaid_count
    })

@app.route('/api/group-orders/<share_code>/participants', methods=['GET'])
def get_participants(share_code):
    group_order = GroupOrder.query.filter_by(share_code=share_code).first_or_404()
    name = request.args.get('name')
    
    participants = Participant.query.filter_by(group_order_id=group_order.id)
    if name:
        participants = participants.filter(Participant.name.ilike(f'%{name}%'))
    
    participants = participants.all()
    
    result = []
    for p in participants:
        order_items = OrderItem.query.filter_by(participant_id=p.id).all()
        items_list = []
        for item in order_items:
            menu_item = MenuItem.query.get(item.menu_item_id)
            items_list.append({
                'id': item.id,
                'menu_item_id': item.menu_item_id,
                'name': menu_item.name if menu_item else 'Unknown',
                'quantity': item.quantity,
                'price_at_time': item.price_at_time,
                'note': item.note
            })
        
        result.append({
            'participant': p.to_dict(),
            'items': items_list,
            'total': sum(item.price_at_time * item.quantity for item in order_items)
        })
    
    return jsonify(result)

@app.route('/api/group-orders/<share_code>/join', methods=['POST'])
def join_group_order(share_code):
    group_order = GroupOrder.query.filter_by(share_code=share_code).first_or_404()
    
    if group_order.status not in ['active']:
        return jsonify({'success': False, 'error': '拼单已结束或过期', 'status': group_order.status}), 400
    
    if group_order.expires_at and datetime.utcnow() > group_order.expires_at:
        group_order.status = 'expired'
        db.session.commit()
        return jsonify({'success': False, 'error': '拼单已过期', 'status': 'expired'}), 400
    
    data = request.json
    name = data.get('name', '').strip()
    
    existing_participant = Participant.query.filter_by(
        group_order_id=group_order.id,
        name=name
    ).first()
    
    is_update = False
    if existing_participant:
        is_update = True
        OrderItem.query.filter_by(participant_id=existing_participant.id).delete()
        existing_participant.phone = data.get('phone')
        existing_participant.note = data.get('note')
        participant = existing_participant
    else:
        participant = Participant(
            group_order_id=group_order.id,
            name=name,
            phone=data.get('phone'),
            note=data.get('note')
        )
        db.session.add(participant)
        db.session.flush()
    
    items = data.get('items', [])
    for item_data in items:
        menu_item = MenuItem.query.get(item_data.get('menu_item_id'))
        if menu_item:
            order_item = OrderItem(
                participant_id=participant.id,
                menu_item_id=menu_item.id,
                quantity=item_data.get('quantity', 1),
                price_at_time=menu_item.price,
                note=item_data.get('note')
            )
            db.session.add(order_item)
    
    db.session.commit()
    
    order_items = OrderItem.query.filter_by(participant_id=participant.id).all()
    total = sum(item.price_at_time * item.quantity for item in order_items)
    
    return jsonify({
        'success': True,
        'participant': participant.to_dict(),
        'items': [item.to_dict() for item in order_items],
        'total': total,
        'is_update': is_update
    })

@app.route('/api/participants/<int:participant_id>/pay', methods=['POST'])
def mark_as_paid(participant_id):
    participant = Participant.query.get_or_404(participant_id)
    data = request.json
    
    participant.paid = data.get('paid', True)
    if participant.paid:
        participant.paid_at = datetime.utcnow()
    else:
        participant.paid_at = None
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'participant': participant.to_dict()
    })

@app.route('/api/group-orders/<share_code>/participants/<int:participant_id>', methods=['DELETE'])
def delete_participant(share_code, participant_id):
    group_order = GroupOrder.query.filter_by(share_code=share_code).first_or_404()
    participant = Participant.query.get_or_404(participant_id)
    
    if participant.group_order_id != group_order.id:
        return jsonify({'success': False, 'error': '权限不足'}), 403
    
    try:
        db.session.delete(participant)
        db.session.commit()
        return jsonify({
            'success': True,
            'message': '参与者已删除'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/group-orders/<share_code>/close', methods=['POST'])
def close_group_order(share_code):
    group_order = GroupOrder.query.filter_by(share_code=share_code).first_or_404()
    group_order.status = 'closed'
    db.session.commit()
    
    return jsonify({
        'success': True,
        'group_order': group_order.to_dict()
    })

@app.route('/api/group-orders/<share_code>/reopen', methods=['POST'])
def reopen_group_order(share_code):
    group_order = GroupOrder.query.filter_by(share_code=share_code).first_or_404()
    group_order.status = 'active'
    group_order.expires_at = datetime.utcnow() + timedelta(hours=1)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'group_order': group_order.to_dict()
    })

@app.route('/api/group-orders/<share_code>', methods=['DELETE'])
def delete_group_order(share_code):
    group_order = GroupOrder.query.filter_by(share_code=share_code).first_or_404()
    
    try:
        db.session.delete(group_order)
        db.session.commit()
        return jsonify({
            'success': True,
            'message': '拼单已删除'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/group-orders/<share_code>/save-template', methods=['POST'])
def save_as_template(share_code):
    group_order = GroupOrder.query.filter_by(share_code=share_code).first_or_404()
    data = request.json
    
    participants = Participant.query.filter_by(group_order_id=group_order.id).all()
    
    template_items = []
    for p in participants:
        order_items = OrderItem.query.filter_by(participant_id=p.id).all()
        for item in order_items:
            template_items.append({
                'menu_item_id': item.menu_item_id,
                'quantity': item.quantity,
                'note': item.note
            })
    
    template = MenuTemplate(
        name=data.get('name', f'{group_order.merchant.name} - 常用组合'),
        merchant_id=group_order.merchant_id
    )
    template.set_items(template_items)
    
    db.session.add(template)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'template': template.to_dict()
    })

@app.route('/api/batches', methods=['POST'])
def create_batch():
    data = request.json
    
    share_code = generate_share_code()
    while OrderBatch.query.filter_by(share_code=share_code).first():
        share_code = generate_share_code()
    
    expires_hours = data.get('expires_hours', 2)
    expires_at = datetime.utcnow() + timedelta(hours=expires_hours)
    
    batch = OrderBatch(
        share_code=share_code,
        initiator_name=data.get('initiator_name'),
        initiator_phone=data.get('initiator_phone'),
        expires_at=expires_at
    )
    
    db.session.add(batch)
    db.session.flush()
    
    merchant_ids = data.get('merchant_ids', [])
    created_orders = []
    
    for merchant_id in merchant_ids:
        merchant = Merchant.query.get(merchant_id)
        if merchant:
            order_code = generate_share_code()
            while GroupOrder.query.filter_by(share_code=order_code).first():
                order_code = generate_share_code()
            
            group_order = GroupOrder(
                merchant_id=merchant_id,
                batch_id=batch.id,
                share_code=order_code,
                initiator_name=data.get('initiator_name'),
                initiator_phone=data.get('initiator_phone'),
                expires_at=expires_at
            )
            db.session.add(group_order)
            created_orders.append(group_order)
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'batch': batch.to_dict(),
        'group_orders': [o.to_dict() for o in created_orders],
        'share_link': f'/join/{share_code}'
    })

@app.route('/api/batches/<share_code>', methods=['GET'])
def get_batch(share_code):
    batch = OrderBatch.query.filter_by(share_code=share_code).first_or_404()
    
    group_orders = GroupOrder.query.filter_by(batch_id=batch.id).all()
    
    if batch.expires_at and datetime.utcnow() > batch.expires_at:
        batch.status = 'expired'
        for go in group_orders:
            if go.status == 'active':
                go.status = 'expired'
        db.session.commit()
    
    return jsonify({
        'batch': batch.to_dict(),
        'group_orders': [go.to_dict() for go in group_orders]
    })

@app.route('/api/batches/<share_code>/summary', methods=['GET'])
def get_batch_summary(share_code):
    batch = OrderBatch.query.filter_by(share_code=share_code).first_or_404()
    group_orders = GroupOrder.query.filter_by(batch_id=batch.id).all()
    
    all_participants_data = {}
    merchant_summaries = []
    total_grand_total = 0
    total_paid = 0
    total_unpaid = 0
    
    for go in group_orders:
        participants = Participant.query.filter_by(group_order_id=go.id).all()
        menu_summary = {}
        participant_summary = []
        
        for p in participants:
            order_items = OrderItem.query.filter_by(participant_id=p.id).all()
            p_total = sum(item.price_at_time * item.quantity for item in order_items)
            
            if p.name not in all_participants_data:
                all_participants_data[p.name] = {
                    'name': p.name,
                    'total': 0,
                    'paid': p.paid,
                    'paid_at': p.paid_at,
                    'phone': p.phone,
                    'orders_by_merchant': {}
                }
            
            all_participants_data[p.name]['total'] += p_total
            all_participants_data[p.name]['orders_by_merchant'][go.merchant.name] = {
                'total': p_total,
                'merchant_id': go.merchant_id,
                'share_code': go.share_code
            }
            
            if p.paid and all_participants_data[p.name]['paid']:
                pass
            elif not p.paid:
                all_participants_data[p.name]['paid'] = False
            
            items_list = []
            for item in order_items:
                menu_item = MenuItem.query.get(item.menu_item_id)
                item_name = menu_item.name if menu_item else 'Unknown'
                
                items_list.append({
                    'id': item.id,
                    'menu_item_id': item.menu_item_id,
                    'name': item_name,
                    'quantity': item.quantity,
                    'price_at_time': item.price_at_time,
                    'subtotal': item.price_at_time * item.quantity,
                    'note': item.note
                })
                
                if item.menu_item_id not in menu_summary:
                    menu_summary[item.menu_item_id] = {
                        'menu_item_id': item.menu_item_id,
                        'name': item_name,
                        'price': item.price_at_time,
                        'total_quantity': 0,
                        'participants': []
                    }
                
                menu_summary[item.menu_item_id]['total_quantity'] += item.quantity
                if p.name not in menu_summary[item.menu_item_id]['participants']:
                    menu_summary[item.menu_item_id]['participants'].append(p.name)
            
            participant_summary.append({
                'participant': p.to_dict(),
                'items': items_list,
                'total': p_total
            })
        
        go_total = sum(p['total'] for p in participant_summary)
        total_grand_total += go_total
        
        merchant_summaries.append({
            'group_order': go.to_dict(),
            'merchant': go.merchant.to_dict(),
            'participants': participant_summary,
            'menu_summary': sorted(menu_summary.values(), key=lambda x: x['total_quantity'], reverse=True),
            'total': go_total,
            'participant_count': len(participants)
        })
    
    for p_data in all_participants_data.values():
        if p_data['paid']:
            total_paid += p_data['total']
        else:
            total_unpaid += p_data['total']
    
    participants_list = sorted(all_participants_data.values(), key=lambda x: x['total'], reverse=True)
    
    return jsonify({
        'batch': batch.to_dict(),
        'merchant_summaries': merchant_summaries,
        'participants_overview': participants_list,
        'grand_total': total_grand_total,
        'total_paid': total_paid,
        'total_unpaid': total_unpaid,
        'participant_count': len(participants_list)
    })

@app.route('/api/batches/<share_code>/add-merchant', methods=['POST'])
def add_merchant_to_batch(share_code):
    batch = OrderBatch.query.filter_by(share_code=share_code).first_or_404()
    data = request.json
    
    merchant = Merchant.query.get_or_404(data.get('merchant_id'))
    
    order_code = generate_share_code()
    while GroupOrder.query.filter_by(share_code=order_code).first():
        order_code = generate_share_code()
    
    group_order = GroupOrder(
        merchant_id=merchant.id,
        batch_id=batch.id,
        share_code=order_code,
        initiator_name=batch.initiator_name,
        initiator_phone=batch.initiator_phone,
        expires_at=batch.expires_at
    )
    
    db.session.add(group_order)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'group_order': group_order.to_dict()
    })

@app.route('/api/batches/<share_code>/close', methods=['POST'])
def close_batch(share_code):
    batch = OrderBatch.query.filter_by(share_code=share_code).first_or_404()
    batch.status = 'closed'
    
    group_orders = GroupOrder.query.filter_by(batch_id=batch.id).all()
    for go in group_orders:
        if go.status == 'active':
            go.status = 'closed'
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'batch': batch.to_dict()
    })

@app.route('/api/batches/<share_code>', methods=['DELETE'])
def delete_batch(share_code):
    batch = OrderBatch.query.filter_by(share_code=share_code).first_or_404()
    
    try:
        group_orders = GroupOrder.query.filter_by(batch_id=batch.id).all()
        for go in group_orders:
            db.session.delete(go)
        
        db.session.delete(batch)
        db.session.commit()
        return jsonify({
            'success': True,
            'message': '拼单组已删除'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
