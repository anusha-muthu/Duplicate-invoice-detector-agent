# OCI Config Checklist

Confirm all of the following before debugging mixin code:

- the auth signer is constructed and valid
- namespace and bucket names are correct
- compartment id is present for bucket creation
- path templates contain the expected placeholders
- request id is available on `full_request.state.request_id`
- the router passes a serializable request body
