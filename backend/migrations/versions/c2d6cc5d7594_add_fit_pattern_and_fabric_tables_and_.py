"""Add fit, pattern, and fabric tables and relationships

Revision ID: c2d6cc5d7594
Revises: 9a8cca5c6764
Create Date: 2025-09-29 23:06:56.723904

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'c2d6cc5d7594'
down_revision = '9a8cca5c6764'
branch_labels = None
depends_on = None


def upgrade():
    # ### Create the new attribute tables ###
    op.create_table('fabric',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        # Add server_default for is_approved
        sa.Column('is_approved', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        # Add server_default for created_at and make it non-nullable
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )
    op.create_table('fit',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('is_approved', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )
    op.create_table('pattern',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('is_approved', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )

    # ### Modify the clothing_item table to use the new attributes ###
    with op.batch_alter_table('clothing_item', schema=None) as batch_op:
        # Add the new foreign key columns
        batch_op.add_column(sa.Column('fit_id', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('pattern_id', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('fabric_id', sa.Integer(), nullable=True))
        
        # Create the foreign key relationships
        batch_op.create_foreign_key('fk_clothing_item_fabric', 'fabric', ['fabric_id'], ['id'])
        batch_op.create_foreign_key('fk_clothing_item_fit', 'fit', ['fit_id'], ['id'])
        batch_op.create_foreign_key('fk_clothing_item_pattern', 'pattern', ['pattern_id'], ['id'])

        # Drop the old, now-redundant text columns
        batch_op.drop_column('fabric')
        batch_op.drop_column('fit')
        batch_op.drop_column('pattern')
        
def downgrade():
    # ### Drop the new attribute tables ###
    op.drop_table('pattern')
    op.drop_table('fit')
    op.drop_table('fabric')

    # ### Revert the changes to the clothing_item table ###
    with op.batch_alter_table('clothing_item', schema=None) as batch_op:
        # Re-add the old text columns
        batch_op.add_column(sa.Column('pattern', sa.VARCHAR(length=50), nullable=True))
        batch_op.add_column(sa.Column('fit', sa.VARCHAR(length=50), nullable=True))
        batch_op.add_column(sa.Column('fabric', sa.VARCHAR(length=50), nullable=True))
        
        # Drop the foreign key constraints
        batch_op.drop_constraint('fk_clothing_item_pattern', type_='foreignkey')
        batch_op.drop_constraint('fk_clothing_item_fit', type_='foreignkey')
        batch_op.drop_constraint('fk_clothing_item_fabric', type_='foreignkey')
        
        # Drop the new foreign key columns
        batch_op.drop_column('fabric_id')
        batch_op.drop_column('pattern_id')
        batch_op.drop_column('fit_id')
