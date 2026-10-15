import Lake
open Lake DSL

package «ChaosBasins»

@[default_target]
lean_lib Raiz where
  roots := #[`Raiz, `ChaosBasins.Basic, `ChaosBasins.Axiomas, `ChaosBasins.Lemas, `ChaosBasins.Computabilidade]
