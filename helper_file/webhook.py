import os
import logging
import stripe
from fastapi import FastAPI, Request, HTTPException
from dotenv import load_dotenv
from db_management.account_db import AccountDB
from helper_file.invoice_stripe_helper import TIER_LIMITS

load_dotenv()
logging.basicConfig(level=logging.INFO)

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")
WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET")

# Koppel jouw nieuwe Stripe Price ID's aan de juiste tier
PRICE_TO_TIER = {
    os.getenv("STRIPE_STARTER_PRICE_ID"): "starter",
    os.getenv("STRIPE_PRO_PRICE_ID"): "pro",
    os.getenv("STRIPE_BUSINESS_PRICE_ID"): "business",
}

app = FastAPI()


def get_tier_from_subscription(subscription_id: str) -> tuple[str, int]:
    """Haal het abonnement op bij Stripe om de juiste tier en factuurlimiet te bepalen."""
    sub = stripe.Subscription.retrieve(subscription_id)
    price_id = sub["items"]["data"][0]["price"]["id"]
    tier = PRICE_TO_TIER.get(price_id, "starter")
    limit = TIER_LIMITS.get(tier, 100)
    return tier, limit


@app.post("/stripe/webhook")
async def stripe_webhook(request: Request):
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, WEBHOOK_SECRET)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")

    event_type = event["type"]
    data = event["data"]["object"]
    account_db = AccountDB()

    try:
        # 1. EERSTE BETALING VIA PAYMENT LINK
        if event_type == "checkout.session.completed":
            email = (
                data.get("customer_details", {}).get("email")
                or data.get("customer_email")
            )
            customer_id = data.get("customer")
            subscription_id = data.get("subscription")

            if email and subscription_id:
                tier, limit = get_tier_from_subscription(subscription_id)
                updated = account_db.update_subscription_by_email(
                    email=email,
                    subscription_tier=tier,
                    invoice_limit=limit,
                    subscription_status="active",
                    stripe_customer_id=customer_id,
                    stripe_subscription_id=subscription_id,
                )
                logging.info(f"checkout.session.completed ({email} -> {tier}): updated={updated}")

        # 2. MAANDELIJKSE VERLENGING (OF UPGRADE) SUCCESVOL BETAALD
        elif event_type == "invoice.paid":
            subscription_id = data.get("subscription")
            customer_id = data.get("customer")

            if subscription_id:
                tier, limit = get_tier_from_subscription(subscription_id)
                updated = account_db.update_subscription_by_stripe_id(
                    stripe_subscription_id=subscription_id,
                    subscription_tier=tier,
                    invoice_limit=limit,
                    subscription_status="active",
                    stripe_customer_id=customer_id,
                )
                logging.info(f"invoice.paid ({subscription_id} -> {tier}): updated={updated}")

        # 3. MAANDELIJKSE BETALING MISLUKT
        elif event_type == "invoice.payment_failed":
            subscription_id = data.get("subscription")
            customer_id = data.get("customer")

            if subscription_id:
                tier, limit = get_tier_from_subscription(subscription_id)
                updated = account_db.update_subscription_by_stripe_id(
                    stripe_subscription_id=subscription_id,
                    subscription_tier=tier,
                    invoice_limit=limit,
                    subscription_status="past_due",
                    stripe_customer_id=customer_id,
                )
                logging.info(f"invoice.payment_failed ({subscription_id}): updated={updated}")

        # 4. ABONNEMENT STOPGEZET / VERLOPEN
        elif event_type == "customer.subscription.deleted":
            subscription_id = data.get("id")
            customer_id = data.get("customer")

            if subscription_id:
                updated = account_db.update_subscription_by_stripe_id(
                    stripe_subscription_id=subscription_id,
                    subscription_tier="free",
                    invoice_limit=5,
                    subscription_status="canceled",
                    stripe_customer_id=customer_id,
                )
                logging.info(f"customer.subscription.deleted ({subscription_id}): updated={updated}")

    finally:
        account_db.close()

    return {"status": "success"}