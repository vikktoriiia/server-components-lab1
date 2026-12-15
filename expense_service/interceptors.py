from collections import namedtuple

import grpc


class ClientCallDetails(
    namedtuple(
        "ClientCallDetails",
        (
            "method",
            "timeout",
            "metadata",
            "credentials",
            "wait_for_ready",
            "compression",
        ),
    ),
    grpc.ClientCallDetails,
):
    pass


class AuthClientInterceptor(grpc.UnaryUnaryClientInterceptor):
    def __init__(self, token):
        self.token = token

    def intercept_unary_unary(
        self,
        continuation,
        client_call_details,
        request,
    ):
        metadata = list(client_call_details.metadata or [])

        metadata = [
            (key, value)
            for key, value in metadata
            if key.lower() != "authorization"
        ]

        if self.token:
            metadata.append(
                ("authorization", f"Bearer {self.token}")
            )

        details = ClientCallDetails(
            method=client_call_details.method,
            timeout=client_call_details.timeout,
            metadata=metadata,
            credentials=client_call_details.credentials,
            wait_for_ready=client_call_details.wait_for_ready,
            compression=client_call_details.compression,
        )

        return continuation(details, request)
        