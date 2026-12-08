# utils/status_helper.py

STATUS_NEW = "NEW"
STATUS_VALIDATED = "VALIDATED"
STATUS_REJECTED = "REJECTED"
STATUS_BOOKED = "BOOKED"
STATUS_PAID = "PAID"


def get_status_label(status: str) -> str:
    """
    Returns a status with an icon.
    """

    labels = {
        STATUS_NEW: "🔵 NEW",
        STATUS_VALIDATED: "🟢 VALIDATED",
        STATUS_REJECTED: "🔴 REJECTED",
        STATUS_BOOKED: "🟠 BOOKED",
        STATUS_PAID: "✅ PAID"
    }

    return labels.get(status, f"❓ {status}")


def get_status_color(status: str) -> str:
    """
    Returns the color of a status.
    """

    colors = {
        STATUS_NEW: "blue",
        STATUS_VALIDATED: "green",
        STATUS_REJECTED: "red",
        STATUS_BOOKED: "orange",
        STATUS_PAID: "darkgreen"
    }

    return colors.get(status, "gray")


def is_editable(status: str) -> bool:
    """
    Determines if an invoice can still be edited.
    """

    return status in [
        STATUS_NEW,
        STATUS_REJECTED
    ]


def can_be_booked(status: str) -> bool:
    """
    Only validated invoices can be booked.
    """

    return status == STATUS_VALIDATED


def can_be_paid(status: str) -> bool:
    """
    Only booked invoices can be paid.
    """

    return status == STATUS_BOOKED


def get_next_status(status: str) -> str | None:
    """
    Returns the next status in the workflow.
    """

    workflow = {
        STATUS_NEW: STATUS_VALIDATED,
        STATUS_VALIDATED: STATUS_BOOKED,
        STATUS_BOOKED: STATUS_PAID
    }

    return workflow.get(status)


def get_allowed_transitions(status: str) -> list[str]:
    """
    Returns all allowed transitions.
    """

    transitions = {
        STATUS_NEW: [
            STATUS_VALIDATED,
            STATUS_REJECTED
        ],

        STATUS_REJECTED: [
            STATUS_VALIDATED
        ],

        STATUS_VALIDATED: [
            STATUS_BOOKED
        ],

        STATUS_BOOKED: [
            STATUS_PAID
        ],

        STATUS_PAID: []
    }

    return transitions.get(status, [])