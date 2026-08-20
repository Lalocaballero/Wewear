"""Add google_id to User and update season column in ClothingItem

Revision ID: 3051cc058305
Revises: 810a5987fbcb
Create Date: 2025-09-21 18:37:26.483738

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '3051cc058305'
down_revision = '810a5987fbcb'
branch_labels = None
depends_on = None


def upgrade():
    # ### This is the real change for the 'season' column ###
    # In your upgrade() function
    with op.batch_alter_table('clothing_item', schema=None) as batch_op:
        batch_op.alter_column('season',
              existing_type=sa.VARCHAR(length=20),
              type_=sa.JSON(),
              existing_nullable=True,
              postgresql_using="""
                  CASE
                      WHEN lower(season) = 'all' THEN '["Spring", "Summer", "Fall", "Winter"]'::json
                      ELSE ('["' || season || '"]')::json
                  END
              """
        )

def downgrade():
    # ### This reverses the 'season' column change ###
    # In your downgrade() function
    with op.batch_alter_table('clothing_item', schema=None) as batch_op:
        batch_op.alter_column('season',
              existing_type=sa.JSON(),
              type_=sa.VARCHAR(length=20),
              existing_nullable=True,
              postgresql_using="season->>0" # Takes the first element of the JSON array
        )