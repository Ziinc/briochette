//! A component set check goes through the host's `check_components`: its
//! answer is the app's. A process of its own: one interpreter per process.

mod common;

use common::*;
use levain_abi::ABI_VERSION;

const APP: &str = r#"
import json
import _briochette

def main():
    answers = [_briochette.check_components('{"gpui-kit":"abc"}'),
               _briochette.check_components('{"mismatched":"x"}')]
    _briochette.render(0, json.dumps({"root": json.dumps(answers)}))
"#;

#[test]
fn the_hosts_answer_is_the_apps() {
    let dir = app(r#"{"app": "checking:main"}"#, &[("checking.py", APP)]);
    briochette_cpython::start(dir.path().to_owned(), None, host(ABI_VERSION)).unwrap();
    let frame = wait_render(0, |f| f.get("root").is_some());
    assert_eq!(frame["root"], "[true, false]");
    assert_eq!(
        *CHECKED.lock().unwrap(),
        [r#"{"gpui-kit":"abc"}"#, r#"{"mismatched":"x"}"#]
    );
}
