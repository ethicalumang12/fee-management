import datetime
import db

__tablename__ = 'students'
id = db.Column(db.Integer, primary_key=True)
roll_no = db.Column(db.String(30), unique=True, nullable=False)
name = db.Column(db.String(120), nullable=False)
email = db.Column(db.String(120), unique=True, nullable=False)
password_hash = db.Column(db.String(128), nullable=False)
standard = db.Column(db.String(10))
section = db.Column(db.String(5))
parent_phone = db.Column(db.String(20))
created_at = db.Column(db.DateTime, default=datetime.utcnow)


class FeeTransaction(db.Model):
__tablename__ = 'fee_transactions'
id = db.Column(db.Integer, primary_key=True)
student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
amount = db.Column(db.Float, nullable=False)
currency = db.Column(db.String(10), default='INR')
stripe_session_id = db.Column(db.String(200))
status = db.Column(db.String(30), default='pending')
created_at = db.Column(db.DateTime, default=datetime.utcnow)


student = db.relationship('Student', backref=db.backref('transactions', lazy=True))