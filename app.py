from flask import Flask, request, jsonify, send_from_directory
import os
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_cors import CORS
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta, timezone
from config import Config

# 北京时区
BEIJING_TZ = timezone(timedelta(hours=8))

def now_beijing():
    return datetime.now(BEIJING_TZ)
from models import db, User, Opportunity, FollowUp

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = None


@login_manager.unauthorized_handler
def unauthorized():
    return jsonify({
        'success': False,
        'message': '认证失败，请先登录'
    }), 401


@app.route('/')
def index():
    return send_from_directory('static', 'login.html')


@app.route('/<path:path>')
def serve_static(path):
    if os.path.exists(os.path.join('static', path)):
        return send_from_directory('static', path)
    return send_from_directory('static', 'login.html')


@app.route('/api/me', methods=['GET'])
def api_me():
    if current_user.is_authenticated:
        return jsonify({
            'success': True,
            'data': {
                'id': current_user.id,
                'username': current_user.username
            }
        })
    return jsonify({'success': False, 'message': '未登录'}), 401


# ========== 认证 API 接口 ==========

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json()
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'success': False, 'message': '缺少用户名或密码'}), 400

    username = data.get('username')
    password = data.get('password')

    user = User.query.filter_by(username=username).first()
    if user and user.check_password(password):
        login_user(user)
        return jsonify({
            'success': True,
            'message': '登录成功',
            'data': {
                'id': user.id,
                'username': user.username
            }
        })
    else:
        return jsonify({'success': False, 'message': '账号或密码错误'}), 401


@app.route('/api/logout', methods=['POST'])
@login_required
def api_logout():
    logout_user()
    return jsonify({'success': True, 'message': '登出成功'})





# 检查并移动机会到公海（超过2分钟没有跟进记录）
def check_public_sea():
    # 找出不在公海的机会（is_public == False）
    opportunities = Opportunity.query.filter(Opportunity.is_public == False).all()
    now = now_beijing()

    for opp in opportunities:
        # 获取该机会的最后跟进时间
        last_follow_up = FollowUp.query.filter_by(opportunity_id=opp.id).order_by(FollowUp.follow_up_time.desc()).first()

        # 只有有跟进记录的机会才检查是否掉落公海
        if not last_follow_up:
            continue

        last_time = last_follow_up.follow_up_time

        # 转换为 naive datetime 进行比较（去除时区信息）
        if last_time.tzinfo:
            last_time = last_time.replace(tzinfo=None)

        # 超过2分钟没有跟进，掉落公海
        if (now.replace(tzinfo=None) - last_time) > timedelta(minutes=2):
            opp.is_public = True
            opp.public_time = now

    db.session.commit()


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))





# ========== JSON API 接口 ==========

def opportunity_to_json(opp):
    """将机会对象转换为字典"""
    return {
        'id': opp.id,
        'name': opp.name,
        'customer_name': opp.customer_name,
        'amount': float(opp.amount) if opp.amount else 0,
        'stage': opp.stage,
        'owner': opp.owner,
        'is_public': bool(opp.is_public) if opp.is_public is not None else False,
        'public_time': opp.public_time.strftime('%Y-%m-%d %H:%M:%S') if opp.public_time else None,
        'expected_close_date': opp.expected_close_date.strftime('%Y-%m-%d') if opp.expected_close_date else None,
        'description': opp.description,
        'created_at': opp.created_at.strftime('%Y-%m-%d %H:%M:%S') if opp.created_at else None,
        'updated_at': opp.updated_at.strftime('%Y-%m-%d %H:%M:%S') if opp.updated_at else None
    }

def followup_to_json(fu):
    """将跟进记录对象转换为字典"""
    return {
        'id': fu.id,
        'opportunity_id': fu.opportunity_id,
        'follow_up_time': fu.follow_up_time.strftime('%Y-%m-%d %H:%M:%S') if fu.follow_up_time else None,
        'method': fu.method,
        'content': fu.content,
        'operator': fu.operator,
        'created_at': fu.created_at.strftime('%Y-%m-%d %H:%M:%S') if fu.created_at else None
    }


# 机会管理 API

@app.route('/api/opportunities', methods=['GET'])
@login_required
def api_get_opportunities():
    """获取我的机会列表"""
    check_public_sea()
    opportunities_list = Opportunity.query.filter(
        Opportunity.is_public == False,
        Opportunity.owner == current_user.username
    ).order_by(Opportunity.updated_at.desc()).all()
    return jsonify({
        'success': True,
        'data': [opportunity_to_json(opp) for opp in opportunities_list]
    })


@app.route('/api/public', methods=['GET'])
@login_required
def api_get_public_sea():
    """获取公海列表"""
    check_public_sea()
    opportunities_list = Opportunity.query.filter(Opportunity.is_public == True).order_by(Opportunity.public_time.desc()).all()
    return jsonify({
        'success': True,
        'data': [opportunity_to_json(opp) for opp in opportunities_list]
    })


@app.route('/api/opportunities', methods=['POST'])
@login_required
def api_create_opportunity():
    """新增机会"""
    data = request.get_json()
    if not data or not data.get('name') or not data.get('customer_name') or not data.get('stage'):
        return jsonify({'success': False, 'message': '缺少必填参数'}), 400

    opportunity = Opportunity(
        name=data.get('name'),
        customer_name=data.get('customer_name'),
        amount=float(data.get('amount') or 0),
        stage=data.get('stage'),
        owner=current_user.username,
        expected_close_date=datetime.strptime(data['expected_close_date'], '%Y-%m-%d').date() if data.get('expected_close_date') else None,
        description=data.get('description', '')
    )
    db.session.add(opportunity)
    db.session.commit()
    return jsonify({
        'success': True,
        'message': '机会创建成功',
        'data': opportunity_to_json(opportunity)
    })


@app.route('/api/opportunities/<int:id>', methods=['GET'])
@login_required
def api_get_opportunity(id):
    """获取机会详情"""
    opportunity = Opportunity.query.get_or_404(id)
    return jsonify({
        'success': True,
        'data': opportunity_to_json(opportunity)
    })


@app.route('/api/opportunities/<int:id>', methods=['PUT'])
@login_required
def api_update_opportunity(id):
    """编辑机会"""
    opportunity = Opportunity.query.get_or_404(id)
    data = request.get_json()

    opportunity.name = data.get('name', opportunity.name)
    opportunity.customer_name = data.get('customer_name', opportunity.customer_name)
    opportunity.amount = float(data.get('amount') or 0)
    opportunity.stage = data.get('stage', opportunity.stage)
    opportunity.owner = data.get('owner', opportunity.owner)

    if data.get('expected_close_date'):
        opportunity.expected_close_date = datetime.strptime(data['expected_close_date'], '%Y-%m-%d').date()
    else:
        opportunity.expected_close_date = None

    opportunity.description = data.get('description', opportunity.description)
    opportunity.updated_at = now_beijing()

    db.session.commit()
    return jsonify({
        'success': True,
        'message': '机会更新成功',
        'data': opportunity_to_json(opportunity)
    })


@app.route('/api/opportunities/<int:id>', methods=['DELETE'])
@login_required
def api_delete_opportunity(id):
    """删除机会"""
    opportunity = Opportunity.query.get_or_404(id)
    db.session.delete(opportunity)
    db.session.commit()
    return jsonify({
        'success': True,
        'message': '机会删除成功'
    })


@app.route('/api/opportunities/<int:id>/claim', methods=['POST'])
@login_required
def api_claim_opportunity(id):
    """认领机会"""
    opportunity = Opportunity.query.get_or_404(id)
    opportunity.is_public = 0
    opportunity.owner = current_user.username
    opportunity.public_time = None
    opportunity.updated_at = now_beijing()
    db.session.commit()
    return jsonify({
        'success': True,
        'message': '认领成功'
    })


# 跟进记录 API

@app.route('/api/opportunities/<int:opportunity_id>/follow_ups', methods=['GET'])
@login_required
def api_get_follow_ups(opportunity_id):
    """获取跟进记录列表"""
    Opportunity.query.get_or_404(opportunity_id)
    follow_ups = FollowUp.query.filter_by(opportunity_id=opportunity_id).order_by(FollowUp.follow_up_time.desc()).all()
    return jsonify({
        'success': True,
        'data': [followup_to_json(fu) for fu in follow_ups]
    })


@app.route('/api/opportunities/<int:opportunity_id>/follow_ups', methods=['POST'])
@login_required
def api_create_follow_up(opportunity_id):
    """新增跟进记录"""
    opportunity = Opportunity.query.get_or_404(opportunity_id)
    data = request.get_json()

    content = data.get('content', '')
    if len(content) < 5:
        return jsonify({'success': False, 'message': '跟进内容不少于5个字'}), 400

    follow_up = FollowUp(
        opportunity_id=opportunity_id,
        follow_up_time=datetime.strptime(data['follow_up_time'], '%Y-%m-%dT%H:%M'),
        method=data.get('method'),
        content=content,
        operator=current_user.username
    )
    db.session.add(follow_up)
    opportunity.updated_at = now_beijing()
    db.session.commit()

    return jsonify({
        'success': True,
        'message': '跟进记录添加成功',
        'data': followup_to_json(follow_up)
    })


@app.route('/api/follow_ups/<int:id>', methods=['PUT'])
@login_required
def api_update_follow_up(id):
    """编辑跟进记录"""
    follow_up = FollowUp.query.get_or_404(id)
    data = request.get_json()

    content = data.get('content', follow_up.content)
    if len(content) < 5:
        return jsonify({'success': False, 'message': '跟进内容不少于5个字'}), 400

    follow_up.follow_up_time = datetime.strptime(data['follow_up_time'], '%Y-%m-%dT%H:%M') if data.get('follow_up_time') else follow_up.follow_up_time
    follow_up.method = data.get('method', follow_up.method)
    follow_up.content = content

    db.session.commit()
    return jsonify({
        'success': True,
        'message': '跟进记录更新成功',
        'data': followup_to_json(follow_up)
    })


@app.route('/api/follow_ups/<int:id>', methods=['DELETE'])
@login_required
def api_delete_follow_up(id):
    """删除跟进记录"""
    follow_up = FollowUp.query.get_or_404(id)
    db.session.delete(follow_up)
    db.session.commit()
    return jsonify({
        'success': True,
        'message': '跟进记录删除成功'
    })


# 创建数据库并添加默认用户
def init_db():
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin')
            admin.set_password('123456')
            db.session.add(admin)
            db.session.commit()
            print('默认账号已创建: admin / 123456')


if __name__ == '__main__':
    init_db()
    app.run(debug=True)
