"""Convert text-based json fields to native json

Revision ID: 986de0744d09
Revises: 3051cc058305
Create Date: 2025-09-21 20:59:38.990607

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '986de0744d09'
down_revision = '3051cc058305'
branch_labels = None
depends_on = None


def upgrade():
    # Helper SQL to safely cast text to JSON, handling nulls and empty strings
    json_cast_helper = "CASE WHEN {col} IS NULL OR {col} = '' THEN NULL ELSE {col}::json END"

    with op.batch_alter_table('clothing_item', schema=None) as batch_op:
        batch_op.alter_column('mood_tags',
               existing_type=sa.TEXT(),
               type_=sa.JSON(),
               postgresql_using=json_cast_helper.format(col='mood_tags'))
        
        batch_op.alter_column('custom_tags',
               existing_type=sa.TEXT(),
               type_=sa.JSON(),
               postgresql_using=json_cast_helper.format(col='custom_tags'))
        
        batch_op.alter_column('care_instructions',
               existing_type=sa.TEXT(),
               type_=sa.JSON(),
               postgresql_using=json_cast_helper.format(col='care_instructions'))


def downgrade():
    with op.batch_alter_table('clothing_item', schema=None) as batch_op:
        batch_op.alter_column('care_instructions',
               existing_type=sa.JSON(),
               type_=sa.TEXT(),
               postgresql_using='care_instructions::text')

        batch_op.alter_column('custom_tags',
               existing_type=sa.JSON(),
               type_=sa.TEXT(),
               postgresql_using='custom_tags::text')

        batch_op.alter_column('mood_tags',
               existing_type=sa.JSON(),
               type_=sa.TEXT(),
               postgresql_using='mood_tags::text')
