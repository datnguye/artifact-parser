#[pyo3::pymodule]
mod _native {
    use jiter::Jiter;
    use pyo3::exceptions::PyValueError;
    use pyo3::prelude::*;
    use pyo3::types::PyDict;

    fn invalid(error: impl std::fmt::Display) -> PyErr {
        PyValueError::new_err(format!("Invalid JSON: {error}"))
    }

    /// Map each key of the JSON object at `data[start:end]` to its value's
    /// `(start, end)` byte span, without building the values.
    #[pyfunction]
    fn index_object<'py>(
        py: Python<'py>,
        data: &[u8],
        start: usize,
        end: usize,
    ) -> PyResult<Bound<'py, PyDict>> {
        let object = data
            .get(start..end)
            .ok_or_else(|| invalid("span out of range"))?;
        let mut json = Jiter::new(object).with_allow_inf_nan();
        let spans = PyDict::new(py);
        let mut key = json.next_object().map_err(invalid)?.map(str::to_owned);
        while let Some(name) = key {
            let value = json.peek().map_err(invalid)?;
            let from = start + json.current_index();
            json.known_skip(value).map_err(invalid)?;
            spans.set_item(name, (from, start + json.current_index()))?;
            key = json.next_key().map_err(invalid)?.map(str::to_owned);
        }
        json.finish().map_err(invalid)?;
        Ok(spans)
    }
}
