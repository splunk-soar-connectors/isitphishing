**Unreleased**

* Migrated isitPhishing to the Splunk SOAR SDK. Requires Splunk SOAR 7.0.0 or later and Python 3.13 or 3.14.
* Existing assets and the `url reputation` action retain their identifiers, inputs, runtime datapaths, and Reputation table column.
* The generated manifest lists the four verdicts the action accepts. The SDK generates standard connectivity datapaths and uses `failure` as its manifest status example. SOAR still returns `failed` at runtime. The generated manifest omits the legacy examples on the message and URL parameter datapaths.
* Test connectivity now requires a valid reputation verdict and reports `Test connectivity successful` on success. The connector reports HTTP status for unsuccessful HTTP responses and rejects HTML and non-text responses.
* Failure messages include recognized vendor error verdicts or a generic diagnostic to prevent exposure of credentials in upstream error text.
