"""
Handler: create payment transaction
SPDX - License - Identifier: LGPL - 3.0 - or -later
Auteurs : Gabriel C. Ullmann, Fabio Petrillo, 2025
"""
import requests
from logger import Logger
from handlers.handler import Handler
from order_saga_state import OrderSagaState
from opentelemetry import trace

class CreatePaymentHandler(Handler):
    """ Handle the creation of a payment transaction for a given order. Trigger rollback of previous steps in case of failure. """

    def __init__(self, order_id, order_data):
        """ Constructor method """
        self.order_id = order_id
        self.order_data = order_data
        self.total_amount = 0
        super().__init__()

    def run(self):
        """Call payment microservice to generate payment transaction"""
        with tracer.start_as_current_span("handler-create-payment"):
            try:
                # Effectuer une requête à /orders pour obtenir le total_amount de la commande (que sera utilisé pour démander la transaction de paiement)
                """
                GET my-api-gateway-address/order/{id} ...
                """
                order_reponse = requests.get(
                    f"{config.API_GATEWAY_URL}/store-manager-api/orders/{self.order_id}", 
                    headers={'Content-Type': 'application/json'}
                )

                if not order_respond.ok : 
                    self.logger.error(f"Impossible de récupérer la commande : {order_response.status_code}")
                    return OrderSagaState.INCREASING_STOCK

                order_data = order_response.json()
                self.total_amount = order_data.get("total_amount")  

                # Effectuer une requête à /payments pour créer une transaction de paiement
                """
                POST my-api-gateway-address/payments ...
                json={ voir collection Postman pour en savoir plus ... }
                """
                payment_payload = {
                    "user_id": self.order_data.get("user_id"),
                    "order_id": self.order_id,
                    "total_amount": self.total_amount
                }

                response_ok = requests.post(
                    f"{config.API_GATEWAY_URL}/payments-api/payments/", 
                    json=payment_payload,
                    headers={'Content-Type': 'application/json'}                
                )

                if response_ok:
                    self.logger.debug("La création d'une transaction de paiement a réussi")
                    return OrderSagaState.COMPLETED
                else:
                    self.logger.error(f"Erreur : {response_ok}")
                    return OrderSagaState.INCREASING_STOCK

            except Exception as e:
                self.logger.error("La création d'une transaction de paiement a échoué : " + str(e))
                return OrderSagaState.INCREASING_STOCK
        
    def rollback(self):
        """Call payment microservice to delete payment transaction"""
        # ATTENTION: Nous pourrions utiliser cette méthode si nous avions des étapes supplémentaires, mais ce n'est pas le cas actuellement, elle restera donc INUTILISÉE.
        self.logger.debug("La suppression d'une transaction de paiement a réussi")
        return OrderSagaState.INCREASING_STOCK