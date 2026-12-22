import argparse,getpass
from app.core import create_user
p=argparse.ArgumentParser(); p.add_argument('username'); p.add_argument('--role',choices=['admin','analyst','viewer'],default='analyst'); a=p.parse_args(); create_user(a.username,getpass.getpass('Password (12+ characters): '),a.role); print('User created')
