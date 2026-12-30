"""normalize book authors

Revision ID: 2df2ae2ddc32
Revises: f6f1bf69d402
Create Date: 2026-12-28 16:11:36.095936

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2df2ae2ddc32'
down_revision: Union[str, Sequence[str], None] = 'f6f1bf69d402'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "authors",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(200), nullable=False)
    )
    op.execute(
        sa.text(
        """
            INSERT INTO authors (name)
            SELECT DISTINCT author
            FROM books; 
        """
        )
    )
    op.add_column(
        "books",
        sa.Column(
            "author_id",
            sa.Integer(),
            nullable=True
        )    
    )
    op.execute(
        sa.text(
        """
            UPDATE books
            SET author_id = authors.id
            FROM authors
            WHERE books.author = authors.name;
        """
        )
    )
    op.alter_column(
        "books",
        "author_id",
        existing_type=sa.Integer(),
        nullable=False
    )
    op.create_foreign_key(
        "fk_books_author_id_authors",
        "books",
        "authors",
        ["author_id"],
        ["id"],
        ondelete="RESTRICT"
    )
    op.drop_constraint(
        "uq_books_title_author",
        "books",
        type_="unique"
    )
    op.drop_column(
        "books",
        "author"
    )
    op.create_unique_constraint(
        "uq_books_title_author_id",
        "books",
        ["title", "author_id"]
    )

def downgrade() -> None:
    """Downgrade schema."""

    # 1. Recreate the old author column
    op.add_column(
        "books",
        sa.Column("author", sa.String(100), nullable=True)
    )

    # 2. Restore author names from the authors table
    op.execute(
        sa.text("""
            UPDATE books
            SET author = authors.name
            FROM authors
            WHERE books.author_id = authors.id;
        """)
    )

    # 3. Make author mandatory again
    op.alter_column(
        "books",
        "author",
        existing_type=sa.String(100),
        nullable=False
    )

    # 4. Remove constraints using author_id
    op.drop_constraint(
        "uq_books_title_author_id",
        "books",
        type_="unique"
    )

    op.drop_constraint(
        "fk_books_author_id_authors",
        "books",
        type_="foreignkey"
    )

    # 5. Remove the new relationship
    op.drop_column("books", "author_id")
    op.drop_table("authors")

    # 6. Restore the original unique constraint
    op.create_unique_constraint(
        "uq_books_title_author",
        "books",
        ["title", "author"]
    )