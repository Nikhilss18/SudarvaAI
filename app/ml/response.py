
"""
SUDARVA AI
Response Intelligence Engine v4

Features:
- 27 intent-specific response templates
- Sentiment-aware communication
- Priority-aware communication
- Generic fallback for unknown intents
"""


def generate_summary(message, intent, sentiment, priority):
    return (
        f"Customer contacted support about "
        f"{intent.replace('_', ' ')}. "
        f"Customer sentiment is {sentiment}. "
        f"Ticket priority is {priority}. "
        f"Original message: {message}"
    )


RESPONSES = {
    "cancel_order": (
        "We can help you with your order cancellation. "
        "Please share your order ID so our support team can review your request."
    ),

    "change_order": (
        "We can help you request a change to your order. "
        "Please share your order ID and the changes you would like to make."
    ),

    "change_shipping_address": (
        "We can assist with updating your shipping address. "
        "Please provide your order ID and the correct delivery address."
    ),

    "check_cancellation_fee": (
        "We can help you understand any cancellation charges. "
        "Please share your order ID so our team can review the applicable policy."
    ),

    "check_invoice": (
        "We can help you check your invoice details. "
        "Please share your invoice number or order ID for verification."
    ),

    "check_payment_methods": (
        "We can help you explore the available payment methods. "
        "Please let us know which payment option you would like to know about."
    ),

    "check_refund_policy": (
        "We can explain our refund policy. "
        "Please share your order details so we can identify the applicable conditions."
    ),

    "complaint": (
        "We sincerely appreciate you bringing this matter to our attention. "
        "Please describe the issue and share any relevant order details "
        "so our support team can review your complaint."
    ),

    "contact_customer_service": (
        "Our customer support team is available to assist you. "
        "Please describe your concern so we can direct your request appropriately."
    ),

    "contact_human_agent": (
        "We understand that you would like to speak with a human agent. "
        "Your request can be directed to the appropriate support team."
    ),

    "create_account": (
        "We can help you create a new account. "
        "Please visit the account registration section and follow the instructions."
    ),

    "delete_account": (
        "We can assist with your account deletion request. "
        "Please contact our support team to verify your identity "
        "and review the applicable account deletion process."
    ),

    "delivery_options": (
        "We can help you explore the available delivery options. "
        "Please share your delivery location so the available services can be checked."
    ),

    "delivery_period": (
        "We can help you check the estimated delivery period. "
        "Please share your order ID so our team can review the delivery information."
    ),

    "edit_account": (
        "We can help you update your account information. "
        "Please specify which account details you would like to change."
    ),

    "get_invoice": (
        "We would be happy to help you obtain your invoice. "
        "Please provide your order ID or registered email address "
        "so our support team can locate it."
    ),

    "get_refund": (
        "We can help you check your refund status. "
        "Please share your order ID so our support team can review the request."
    ),

    "newsletter_subscription": (
        "We can help you manage your newsletter subscription. "
        "Please let us know whether you would like to subscribe "
        "or unsubscribe."
    ),

    "payment_issue": (
        "Our support team can review your payment concern. "
        "Please share your transaction reference and order details "
        "so the issue can be investigated."
    ),

    "place_order": (
        "We can guide you through placing an order. "
        "Please let us know which product you are interested in purchasing."
    ),

    "recover_password": (
        "We can help you recover access to your account. "
        "Please use the password recovery option on the login page."
    ),

    "registration_problems": (
        "We can help resolve your account registration issue. "
        "Please describe the problem you encountered during registration."
    ),

    "review": (
        "Thank you for sharing your feedback. "
        "We appreciate your time and would be happy to hear more "
        "about your experience."
    ),

    "set_up_shipping_address": (
        "We can help you set up a shipping address. "
        "Please enter your complete delivery address in your account settings."
    ),

    "switch_account": (
        "We can help you switch between accounts. "
        "Please make sure you have the correct login credentials "
        "for the account you want to access."
    ),

    "track_order": (
        "We would be happy to help track your order. "
        "Please share your order ID so we can check its current status."
    ),

    "track_refund": (
        "We can help you track your refund. "
        "Please share your order ID or refund reference "
        "so our team can check its current status."
    ),
}



def generate_response(intent, sentiment, priority="medium", entities=None):

    entities = entities or {}

    # Safely retrieve extracted customer information
    def get_entity(key):
        values = entities.get(key, [])

        if isinstance(values, str):
            values = [values]

        return [str(value) for value in values if value]

    invoice_numbers = get_entity("invoice_number")
    order_ids = get_entity("order_id")
    payment_references = get_entity("payment_reference")
    amounts = get_entity("amount")

    # Default response
    response = RESPONSES.get(
        intent,
        "Thank you for contacting support. "
        "Please share a few more details about your concern "
        "so our support team can assist you."
    )

    # Entity-aware personalization
    if intent == "check_invoice" and (invoice_numbers or order_ids):

        details = []

        if invoice_numbers:
            details.append(
                f"invoice number {', '.join(invoice_numbers)}"
            )

        if order_ids:
            details.append(
                f"order ID {', '.join(order_ids)}"
            )

        response = (
            "We can help you check your invoice details. "
            f"We have captured your { ' and '.join(details) }. "
            "Our support team can use these details for verification."
        )

    elif intent in [
        "track_order",
        "delivery_period",
        "cancel_order",
        "change_order",
        "change_shipping_address",
        "check_cancellation_fee"
    ] and order_ids:

        response = (
            f"We have captured your order ID "
            f"{', '.join(order_ids)}. "
            "Our support team can use this information "
            "to review your request."
        )

    elif intent in ["get_refund", "track_refund"] and (
        order_ids or payment_references
    ):

        details = []

        if order_ids:
            details.append(f"order ID {', '.join(order_ids)}")

        if payment_references:
            details.append(
                f"payment reference {', '.join(payment_references)}"
            )

        response = (
            f"We have captured your {' and '.join(details)}. "
            "Our support team can use these details "
            "to review your refund request."
        )

    elif intent == "payment_issue" and (
        payment_references or order_ids or amounts
    ):

        details = []

        if payment_references:
            details.append(
                f"payment reference {', '.join(payment_references)}"
            )

        if order_ids:
            details.append(f"order ID {', '.join(order_ids)}")

        if amounts:
            details.append(f"amount {', '.join(amounts)}")

        response = (
            f"We have captured your payment information: "
            f"{', '.join(details)}. "
            "Our support team can use these details "
            "to investigate your payment concern."
        )

    elif intent == "get_invoice" and (order_ids or invoice_numbers):

        details = []

        if order_ids:
            details.append(f"order ID {', '.join(order_ids)}")

        if invoice_numbers:
            details.append(
                f"invoice number {', '.join(invoice_numbers)}"
            )

        response = (
            f"We have captured your {' and '.join(details)}. "
            "Our support team can use these details "
            "to help locate your invoice."
        )

    # Sentiment-aware communication
    if sentiment == "negative":
        response = (
            "We sincerely apologize for the inconvenience. "
            "We understand your concern and appreciate your patience. "
            + response
        )

    elif sentiment == "positive":
        response = (
            "Thank you for reaching out to us. " + response
        )

    # Priority-aware communication
    if priority == "high":
        response += (
            " Your ticket has been identified as high priority "
            "and should be reviewed promptly by the support team."
        )

    elif priority == "medium":
        response += (
            " Our support team will review your request "
            "and assist you as soon as possible."
        )

    return response
