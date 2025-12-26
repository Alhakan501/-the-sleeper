import reflex as rx


config = rx.Config(
   app_name="the_sleeper",
    frontend_packages=[
        "react-icons",
    ],
       plugins=[
        rx.plugins.SitemapPlugin(),
        rx.plugins.TailwindV4Plugin(),
    ]
)