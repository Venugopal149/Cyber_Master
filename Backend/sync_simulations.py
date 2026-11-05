"""Add missing default simulations to an existing installation."""
from services.admin_repository import seed_missing_simulations


if __name__ == '__main__':
    print(f'Added {seed_missing_simulations()} missing simulations.')
