# Rotating proxies

How `scrapy-rotating-proxies-ng` spreads requests over a list of proxies and decides which proxies to trust. These are the words to use in project documentation and in discussions about the package.

## Language

### Proxy states

**working**:
A proxy whose latest **check** ended without a **ban**.
_Avoid_: good, alive

**failing**:
A proxy whose latest **check** ended in a **ban**. It is left alone until its **re-check wait** has passed.
_Avoid_: dead, banned, non-working

**unchecked**:
A proxy without a result yet, or a **failing** proxy whose **re-check wait** has passed.
_Avoid_: reanimated, unknown

### What happens to a request

**ban**:
A response or an error that the ban rules in use attribute to the proxy: by default a status code the rules do not allow, an empty 200 response, or any error. A ban makes the proxy **failing**.
_Avoid_: blocked, banned (said of a proxy)

**proxy retry**:
Sending the same request again through another proxy after a **ban**.
_Avoid_: retry, retrying

**proxy failure**:
A request that ended in a **ban**: the proxy is to blame.
_Avoid_: proxy error

**page failure**:
A request that still ends in a **ban** after all its **proxy retries**: the page itself is treated as the problem.
_Avoid_: page error

### Re-checking

**check**:
A request sent through a proxy, used as evidence about that proxy. The package sends no probe requests.
_Avoid_: probe, health check

**re-check**:
The first request sent through a **failing** proxy after its **re-check wait** has passed.
_Avoid_: reanimation, revive

**re-check wait**:
The time a **failing** proxy is left unused before its **re-check**. It is random and grows with each **outage** of that proxy.
_Avoid_: backoff, delay

**outage**:
One period in which a proxy is **failing**. It starts with a **ban** and ends with the next **re-check**.
_Avoid_: failed attempt
