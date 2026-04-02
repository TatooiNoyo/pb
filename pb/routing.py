from flask.ctx import RequestContext as BaseRequestContext
from werkzeug import routing
from werkzeug.exceptions import HTTPException, MethodNotAllowed, NotFound
from werkzeug.routing import (
    MapAdapter as BaseMapAdapter,
    RequestRedirect,
    Rule as BaseRule,
)

try:
    from werkzeug.routing import RequestSlash, RequestAliasRedirect
except ImportError:

    class RequestSlash(Exception):
        pass

    class RequestAliasRedirect(Exception):
        pass

    class RequestAliasRedirect(Exception):
        pass


from urllib.parse import quote as url_quote

from pb.config import config
from pb.util import get_host_name


class Rule(BaseRule):
    def __init__(self, *args, namespace_only=False, **kwargs):
        self.namespace_only = namespace_only

        super().__init__(*args, **kwargs)

    def match(self, path, request):
        return None

    def match_compare_key(self):
        return (not bool(self.namespace_only),) + super().match_compare_key()


class RequestContext(BaseRequestContext):
    def match_request(self):
        try:
            url_rule, self.request.view_args = self.url_adapter.match(
                None, None, True, None, self.request
            )
            self.request.url_rule = url_rule
        except HTTPException as e:
            self.request.routing_exception = e


# welp, time to write my own framework
class MapAdapter(BaseMapAdapter):
    def match(
        self,
        path_info=None,
        method=None,
        return_rule=False,
        query_args=None,
        request=None,
    ):
        self.map.update()
        if path_info is None:
            path_info = self.path_info
        else:
            path_info = (
                path_info.decode(self.map.charset)
                if isinstance(path_info, bytes)
                else path_info
            )
        if query_args is None:
            query_args = self.query_args
        method = (method or self.default_method).upper()

        domain_part = self.server_name
        if not self.map.host_matching and self.subdomain is not None:
            domain_part = self.subdomain

        try:
            result = self.map._matcher.match(domain_part, path_info, method, False)
        except NotFound as e:
            if e.have_match_for:
                raise MethodNotAllowed(valid_methods=list(e.have_match_for))
            raise NotFound()

        rule, rv = result

        if hasattr(rule, "namespace_only") and rule.namespace_only:
            default = config.get("DEFAULT_NAMESPACE")
            host = get_host_name(request)
            if default and host != default:
                raise NotFound()

        if self.map.redirect_defaults:
            redirect_url = self.get_default_redirect(rule, method, rv, query_args)
            if redirect_url is not None:
                raise RequestRedirect(redirect_url)

        if return_rule:
            return rule, rv
        else:
            return rule.endpoint, rv


import werkzeug.routing
import werkzeug.routing.map

werkzeug.routing.MapAdapter = MapAdapter
werkzeug.routing.map.MapAdapter = MapAdapter
routing.MapAdapter = MapAdapter
