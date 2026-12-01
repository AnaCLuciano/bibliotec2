# BiblioTec — Reglas de negocio

**Dominio:** biblioteca universitaria. El sistema administra el catálogo de libros, el padrón de socios (estudiantes y docentes) y los préstamos de ejemplares físicos.

**Glosario:** *ejemplar* = copia física de un libro · *préstamo activo* = préstamo sin fecha de devolución · *saldo de multas* = suma de multas generadas y no pagadas por un socio.

## Catálogo

- **RN-01** El ISBN de un libro debe tener exactamente 13 dígitos numéricos y ser único en el catálogo.
- **RN-02** Todo libro se registra con al menos 1 ejemplar. Al crearlo, los ejemplares disponibles son iguales al total.
- **RN-03** Al modificar el total de ejemplares, este no puede quedar por debajo de los ejemplares actualmente prestados, y los ejemplares disponibles siempre deben ser igual a total menos prestados.
- **RN-04** Los libros de categoría `REFERENCIA` solo se consultan en sala y no pueden prestarse.
- **RN-05** Un libro con préstamos activos no puede eliminarse.

## Socios

- **RN-06** El correo del socio debe tener formato válido (`usuario@dominio.tld`) y ser único, tanto al registrarlo como al modificarlo.
- **RN-07** El tipo de socio solo puede ser `ESTUDIANTE` o `DOCENTE`.
- **RN-08** Un socio con préstamos activos no puede eliminarse.
- **RN-09** Eliminar un libro o un socio es una baja lógica: el registro se desactiva y el historial de préstamos se conserva.

## Préstamos

- **RN-10** Un socio suspendido no puede solicitar préstamos.
- **RN-11** Límite de préstamos activos simultáneos: 3 para estudiantes y 5 para docentes.
- **RN-12** No se presta un libro sin ejemplares disponibles; cada préstamo descuenta un ejemplar disponible.
- **RN-13** Un socio no puede tener dos préstamos activos del mismo libro.
- **RN-14** Todo préstamo vence 14 días naturales después de la fecha en que se otorga.
- **RN-15** Al devolver un libro se incrementa su disponibilidad en un ejemplar. Un préstamo solo puede devolverse una vez.
- **RN-16** Un préstamo puede renovarse una sola vez, por 7 días adicionales, siempre que no esté vencido y el libro no tenga reservas pendientes.
- **RN-17** Si no hay ejemplares disponibles, el socio puede reservar el libro; las reservas se atienden en orden de llegada (FIFO).
- **RN-18** Debe poder consultarse el listado de préstamos activos, filtrado por socio, y el de préstamos vencidos.

## Multas y suspensiones

- **RN-19** Al devolver con retraso se genera una multa de $5.00 por cada día completo de retraso, con un tope de $100.00 por préstamo.
- **RN-20** La multa se suma al saldo del socio. Cuando el saldo alcanza $50.00 o más, el socio se suspende automáticamente.
- **RN-21** El socio puede pagar su saldo (total o parcialmente). El monto debe ser mayor a cero y no puede exceder el saldo pendiente. Cuando el saldo queda por debajo de $50.00, el socio se reactiva automáticamente.

## Transversales

- **RN-22** Toda operación de alta, modificación, baja, préstamo y devolución debe registrarse en una bitácora de auditoría con fecha y tipo de operación.
