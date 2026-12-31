"""create profiles table and auth signup trigger

Revision ID: 001_create_profiles
Revises:
Create Date: 2026-12-30
"""
from typing import Sequence, Union

from alembic import op

revision: str = "001_create_profiles"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE OR REPLACE FUNCTION public.set_updated_at()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = NOW();
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
        """
    )

    op.execute(
        """
        CREATE TABLE public.profiles (
            id           UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
            display_name VARCHAR(120) NOT NULL,
            role         VARCHAR(20) NOT NULL DEFAULT 'user' CHECK (role IN ('user', 'admin')),
            created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
        """
    )

    op.execute(
        """
        CREATE TRIGGER trg_profiles_updated_at
            BEFORE UPDATE ON public.profiles
            FOR EACH ROW
            EXECUTE FUNCTION public.set_updated_at();
        """
    )

    # Security rule: always force role = 'user' on signup regardless of client payload
    op.execute(
        """
        CREATE OR REPLACE FUNCTION public.handle_new_user()
        RETURNS TRIGGER AS $$
        BEGIN
            INSERT INTO public.profiles (id, display_name, role)
            VALUES (
                NEW.id,
                COALESCE(
                    NULLIF(TRIM(NEW.raw_user_meta_data->>'display_name'), ''),
                    split_part(NEW.email, '@', 1)
                ),
                'user'
            )
            ON CONFLICT (id) DO NOTHING;
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql SECURITY DEFINER SET search_path = public;
        """
    )

    op.execute(
        """
        DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
        CREATE TRIGGER on_auth_user_created
            AFTER INSERT ON auth.users
            FOR EACH ROW
            EXECUTE FUNCTION public.handle_new_user();
        """
    )

    # Lock down table: only backend DB connection accesses profiles; anon/authenticated REST cannot
    op.execute("ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;")
    op.execute("REVOKE ALL ON TABLE public.profiles FROM anon, authenticated;")


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;")
    op.execute("DROP FUNCTION IF EXISTS public.handle_new_user();")
    op.execute("DROP TRIGGER IF EXISTS trg_profiles_updated_at ON public.profiles;")
    op.execute("DROP TABLE IF EXISTS public.profiles;")