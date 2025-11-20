import os
class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'change_this_to_secret')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL',
    'mysql+pymysql://root:password@localhost/school_fee_db')
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:umangsql12@localhost/school_fee_db'

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    STRIPE_SECRET_KEY = os.environ.get('STRIPE_SECRET_KEY', 'sk_test_...')
    STRIPE_PUBLISHABLE_KEY = os.environ.get('STRIPE_PUBLISHABLE_KEY', 'pk_test_...')
