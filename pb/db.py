# -*- coding: utf-8 -*-
"""
db
~~

database functions.

:copyright: Copyright (C) 2015 by the respective authors; see AUTHORS.
:license: GPLv3, see LICENSE for details.
"""

from flask import current_app, g
from gridfs import GridFS
from pymongo import MongoClient


def get_db():
    con = getattr(g, "con", None)
    if con is None:
        mongo_config = current_app.config.get(
            "MONGO", {"host": "localhost", "port": 27017}
        )
        if isinstance(mongo_config, str):
            g.con = con = MongoClient(mongo_config)
        else:
            g.con = con = MongoClient(**mongo_config)
        g.db = con[current_app.config.get("MONGO_DATABASE", "pb")]
    return g.db


def get_fs():
    fs = getattr(g, "fs", None)
    if fs is None:
        g.fs = GridFS(get_db())
    return g.fs


def init_db(app):
    @app.teardown_appcontext
    def teardown_db(exception):
        con = getattr(g, "con", None)
        if con is not None:
            con.close()
