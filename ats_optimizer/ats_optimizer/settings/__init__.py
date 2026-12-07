import os

env = os.environ.get('DJANGO_ENV')
if env is None:
    env = 'production' if os.environ.get('RENDER') else 'development'

if env.lower() == 'production':
    from .prod import *  # noqa: F401, F403
else:
    from .dev import *  # noqa: F401, F403
