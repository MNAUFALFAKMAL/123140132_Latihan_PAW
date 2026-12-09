"""tambah kolom deskripsi pada matkul

Revision ID: 4dc167610da7
Revises: 0297b0a3f0fb
Create Date: 2026-12-09 22:26:33.758762

Catatan: hasil autogenerate sempat ikut mendeteksi tabel mahasiswa dan krs
sebagai "removed table" karena dua tabel itu dibuat lewat schema.sql dan tidak
punya model ORM. Baris drop_table untuk keduanya saya hapus supaya data KRS
tidak ikut terhapus. Yang tersisa hanya perubahan kolom deskripsi.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "4dc167610da7"
down_revision: Union[str, Sequence[str], None] = "0297b0a3f0fb"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column("matkul", sa.Column("deskripsi", sa.Text(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("matkul", "deskripsi")
