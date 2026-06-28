import { createFileRoute } from "@tanstack/react-router";
import { useEffect } from "react";

export const Route = createFileRoute("/")({
  component: Redirect,
});

function Redirect() {
  useEffect(() => {
    window.location.replace("/static/index.html");
  }, []);
  return (
    <div style={{ padding: 24, fontFamily: "system-ui" }}>
      Opening static pages… <a href="/static/index.html">click here</a> if you aren't redirected.
    </div>
  );
}
