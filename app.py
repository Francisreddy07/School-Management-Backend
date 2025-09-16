from bson import ObjectId
from flask import Flask,jsonify, request
from pymongo import MongoClient
from flask_cors import CORS, cross_origin
from flask_jwt_extended import create_access_token, JWTManager, jwt_required, get_jwt_identity
from flask_cors import CORS, cross_origin
from flask_bcrypt import Bcrypt


app = Flask("__name__")
CORS(app, origins=["http://localhost:4200"], supports_credentials=True)

bcrypt= Bcrypt(app)
app.config['JWT_SECRET_KEY'] = "pass"
jwt = JWTManager(app)

#Mongo Connection
client = MongoClient("mongodb+srv://spamwb0119:JxnMvXCSIgL9tEmE@cluster0.baow2r8.mongodb.net/")
db = client["StudentManagementDatabase"]
db2 = client["LoginDetailsDatabase"]

# Collections
studentData = db2["studentData"]
teacherData = db2["teacherData"]
adminData = db2["adminData"]

carditems = db["AdminCards"]
jrteachers = db["Junior Teachers"]
srteachers = db["Senior Teachers"]
stuclass = db["StudentClass"]
students_col = db["students"]

@app.route('/admin-register', methods=['POST'])
@cross_origin(origin='http://localhost:4200', supports_credentials=True)
def admin_register():
    data = request.get_json() or {}
    for f in ['name','email','password']:
        if not data.get(f): return jsonify({'error': f'{f} is required'}), 400
    if adminData.find_one({'email': data['email']}):
        return jsonify({'error': 'User already exists'}), 409
    hashed = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    adminData.insert_one({
        'name': data['name'],
        'email': data['email'],
        'password': hashed,
        # 'phone': data.get('phone',''),
        # 'address': data.get('address',''),
        # 'profileImageUrl': '',
        'role': 'admin'  # Default role
    })
    return jsonify({'message': 'User registered successfully'}), 201

@app.route('/teacher-register', methods=['POST'])
@cross_origin(origin='http://localhost:4200', supports_credentials=True)
def teacher_register():
    data = request.get_json() or {}
    for f in ['name','email','password']:
        if not data.get(f): return jsonify({'error': f'{f} is required'}), 400
    if teacherData.find_one({'email': data['email']}):
        return jsonify({'error': 'User already exists'}), 409
    hashed = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    teacherData.insert_one({
        'name': data['name'],
        'email': data['email'],
        'password': hashed,
        # 'phone': data.get('phone',''),
        # 'address': data.get('address',''),
        # 'profileImageUrl': '',
        'role': 'admin'  # Default role
    })
    return jsonify({'message': 'User registered successfully'}), 201

@app.route('/student-register', methods=['POST'])
@cross_origin(origin='http://localhost:4200', supports_credentials=True)
def student_register():
    data = request.get_json() or {}
    for f in ['name','email','password']:
        if not data.get(f): return jsonify({'error': f'{f} is required'}), 400
    if studentData.find_one({'email': data['email']}):
        return jsonify({'error': 'User already exists'}), 409
    hashed = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    studentData.insert_one({
        'name': data['name'],
        'email': data['email'],
        'password': hashed,
        # 'phone': data.get('phone',''),
        # 'address': data.get('address',''),
        # 'profileImageUrl': '',
        'role': 'admin'  # Default role
    })
    return jsonify({'message': 'User registered successfully'}), 201

@app.route('/login', methods=['POST'])
@cross_origin(origin='http://localhost:4200', supports_credentials=True)
def login():
    data = request.get_json() or {}
    email, password = data.get('email'), data.get('password')
    if not email or not password: return jsonify({'error':'Email and password required'}), 400
    user = UserData.find_one({'email': email})
    if not user: return jsonify({'error':'User not found'}), 404
    if not bcrypt.check_password_hash(user['password'], password):
        return jsonify({'error':'Incorrect password'}), 401
    token = create_access_token(identity={'name': user['name'], 'email': user['email'], 'role': user.get('role', 'user')})
    return jsonify({
        'message':'Login successful',
        'token':token,
        '_id':str(user['_id']),
        'role': user.get('role', 'user')
    }), 200


@app.route('/adminCards', methods=["GET"])
def get_adminCards():
    adminCards = list(carditems.find({}, {'_id':0}))
    return jsonify(adminCards)

@app.route('/classCards', methods=["GET"])
def get_classCards():
    classCards = list(stuclass.find({}, {"_id":0}).sort("Id", 1))
    return jsonify(classCards)

@app.route('/students', methods=["GET"])
def get_students():
    students = list(students_col.find({},{"_id":0}))
    return jsonify(students)

@app.route('/jrteachers',methods=['GET'])
def get_jrteachers():
    jrteachers_data = list(jrteachers.find({},{"_id":0}))
    return jsonify(jrteachers_data)

@app.route('/jrteachers/<teacher_id>', methods=['GET'])
def get_jrteacher(teacher_id):
    teacher = db.jrteachers.find_one({"teacher_id":teacher_id}, {"_id":0})
    if teacher:
        # teacher['_id'] = str(teacher['_id'])
        return jsonify(teacher)
    return jsonify({"error": "Not found"}), 404

@app.route('/students/<id>', methods=['GET'])
def get_student(id):
    student = db.students.find_one({"id": id})  # use custom id field
    if student:
        student['_id'] = str(student['_id'])
        return jsonify(student)
    return jsonify({"error": "Not found"}), 404


@app.route("/insert/bulk/class", methods=["POST"])
def insert_bulk_class():
    data = request.json
    
    insertData = srteachers.insert_many(data)
    print(insertData.inserted_ids)
    return "ok"

@app.route("/delete/bulk/jrteachers", methods=["DELETE"])
def delete_bulk_jrteachers():
    result = srteachers.delete_many({})
    return jsonify({"deleted_count": result.deleted_count})

if __name__ == '__main__':
    app.run(debug=True)