"""stored revisions never change"""

from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE FUNCTION forbid_revision_change() RETURNS trigger AS $$
        BEGIN
            RAISE EXCEPTION 'revisions cannot be changed or deleted'
                USING ERRCODE = 'restrict_violation';
        END;
        $$ LANGUAGE plpgsql
        """
    )
    op.execute(
        """
        CREATE TRIGGER revisions_are_immutable
        BEFORE UPDATE OR DELETE ON revisions
        FOR EACH ROW EXECUTE FUNCTION forbid_revision_change()
        """
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER revisions_are_immutable ON revisions")
    op.execute("DROP FUNCTION forbid_revision_change()")
