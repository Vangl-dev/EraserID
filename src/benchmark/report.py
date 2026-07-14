from pathlib import Path
from datetime import datetime

from src.benchmark.metrics import BenchmarkResult


class BenchmarkReport:
    """Gera relatório de benchmark em Markdown."""

    def __init__(self, results: list[BenchmarkResult]):
        self._results = results

    def generate(self) -> str:
        """Gera o relatório completo."""
        lines = [
            "# Benchmark de Conversão — PDFs Jurídicos",
            "",
            f"**Data:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            f"**Engines testados:** {len(self._results)}",
            "",
        ]

        lines.extend(self._summary_section())
        lines.extend(self._legal_metrics_section())
        lines.extend(self._detailed_section())
        lines.extend(self._comparison_section())
        lines.extend(self._conclusion_section())

        return "\n".join(lines)

    def save(self, output_path: Path) -> Path:
        """Salva o relatório em arquivo."""
        content = self.generate()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(content, encoding="utf-8")
        return output_path

    def _summary_section(self) -> list[str]:
        """Seção de resumo."""
        lines = [
            "## Resumo",
            "",
            "| Engine | Documentos | Sucesso | Tempo Médio | Caracteres | Palavras |",
            "|--------|------------|---------|-------------|------------|----------|",
        ]

        for result in self._results:
            lines.append(
                f"| {result.engine_name} "
                f"| {result.total_documents} "
                f"| {result.successful_documents}/{result.total_documents} "
                f"| {result.avg_processing_time:.3f}s "
                f"| {result.total_characters:,} "
                f"| {result.total_words:,} |"
            )

        lines.append("")
        return lines

    def _legal_metrics_section(self) -> list[str]:
        """Seção de métricas jurídicas."""
        lines = [
            "## Métricas Jurídicas",
            "",
            "| Engine | Processos | CPFs | CNPJs | Artigos | Datas | Valores |",
            "|--------|-----------|------|-------|---------|-------|---------|",
        ]

        for result in self._results:
            lines.append(
                f"| {result.engine_name} "
                f"| {result.total_processos} "
                f"| {result.total_cpfs} "
                f"| {result.total_cnpjs} "
                f"| {result.total_artigos} "
                f"| {result.total_datas} "
                f"| {result.total_valores} |"
            )

        lines.append("")
        return lines

    def _detailed_section(self) -> list[str]:
        """Seção detalhada por engine."""
        lines = ["## Detalhes por Engine", ""]

        for result in self._results:
            lines.append(f"### {result.engine_name}")
            lines.append("")
            lines.append(
                "| Documento | Categoria | Tempo | Caracteres | Palavras | "
                "Processos | CPFs | CNPJs |"
            )
            lines.append(
                "|-----------|-----------|-------|------------|----------| "
                "----------|------|-------|"
            )

            for m in result.metrics:
                if m.success:
                    lines.append(
                        f"| {m.document_path} "
                        f"| {m.document_category} "
                        f"| {m.processing_time:.3f}s "
                        f"| {m.characters_extracted:,} "
                        f"| {m.words:,} "
                        f"| {m.processos_found} "
                        f"| {m.cpfs_found} "
                        f"| {m.cnpjs_found} |"
                    )
                else:
                    lines.append(
                        f"| {m.document_path} "
                        f"| {m.document_category} "
                        f"| ERRO "
                        f"| - "
                        f"| - "
                        f"| - "
                        f"| - "
                        f"| - |"
                    )

            lines.append("")

        return lines

    def _comparison_section(self) -> list[str]:
        """Seção de comparação."""
        lines = ["## Comparação", ""]

        if len(self._results) < 2:
            lines.append("*Nenhum engine para comparar.*")
            lines.append("")
            return lines

        lines.append("### Velocidade")
        lines.append("")
        lines.append("| Engine | Tempo Médio | Documentos/s |")
        lines.append("|--------|-------------|--------------|")

        for result in sorted(
            self._results, key=lambda r: r.avg_processing_time
        ):
            docs_per_sec = (
                result.successful_documents / result.avg_processing_time
                if result.avg_processing_time > 0
                else 0
            )
            lines.append(
                f"| {result.engine_name} "
                f"| {result.avg_processing_time:.3f}s "
                f"| {docs_per_sec:.2f} |"
            )

        lines.append("")

        lines.append("### Extração de Texto")
        lines.append("")
        lines.append("| Engine | Total Caracteres | Total Palavras | Densidade Média |")
        lines.append("|--------|------------------|----------------|-----------------|")

        for result in sorted(
            self._results, key=lambda r: r.total_characters, reverse=True
        ):
            lines.append(
                f"| {result.engine_name} "
                f"| {result.total_characters:,} "
                f"| {result.total_words:,} "
                f"| {result.avg_text_density:.1f} |"
            )

        lines.append("")

        lines.append("### Detecção de Entidades Jurídicas")
        lines.append("")
        lines.append("| Engine | Processos | CPFs | CNPJs | Artigos | Datas | Valores |")
        lines.append("|--------|-----------|------|-------|---------|-------|---------|")

        for result in sorted(
            self._results, key=lambda r: r.total_processos + r.total_cpfs + r.total_cnpjs, reverse=True
        ):
            lines.append(
                f"| {result.engine_name} "
                f"| {result.total_processos} "
                f"| {result.total_cpfs} "
                f"| {result.total_cnpjs} "
                f"| {result.total_artigos} "
                f"| {result.total_datas} "
                f"| {result.total_valores} |"
            )

        lines.append("")

        return lines

    def _conclusion_section(self) -> list[str]:
        """Seção de conclusão."""
        lines = ["## Conclusão", ""]

        if not self._results:
            lines.append("*Nenhum engine testado.*")
            lines.append("")
            return lines

        valid_results = [r for r in self._results if r.successful_documents > 0]

        if not valid_results:
            lines.append("*Nenhum engine processou documentos com sucesso.*")
            lines.append("")
            return lines

        best_time = min(valid_results, key=lambda r: r.avg_processing_time)
        best_chars = max(valid_results, key=lambda r: r.total_characters)
        best_entities = max(
            valid_results,
            key=lambda r: r.total_processos + r.total_cpfs + r.total_cnpjs,
        )

        lines.append("### Melhores Resultados")
        lines.append("")
        lines.append(f"- **Mais rápido:** {best_time.engine_name} ({best_time.avg_processing_time:.3f}s)")
        lines.append(f"- **Mais caracteres:** {best_chars.engine_name} ({best_chars.total_characters:,})")
        lines.append(f"- **Mais entidades jurídicas:** {best_entities.engine_name}")
        lines.append("")

        return lines
