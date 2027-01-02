class RubyAstGen < Formula
  desc "Ruby AST generator tool with support for Ruby 1.8 to 4.0 syntax"
  homepage "https://github.com/AppThreat/ruby_ast_gen"
  version "2.1.3"
  license "Apache-2.0"

  on_macos do
    depends_on macos: :sonoma

    on_arm do
      url "https://github.com/AppThreat/ruby_ast_gen/releases/download/v#{version}/ruby_ast_gen-#{version}-macos-arm64"
      sha256 "aa94f968ddf0cfa040718c75714038d69f43bb22853d8306abb2cee28108c4e3"
    end
    on_intel do
      url "https://github.com/AppThreat/ruby_ast_gen/releases/download/v#{version}/ruby_ast_gen-#{version}-macos-x86_64"
      sha256 "8c8d24b88b2f067f6b0d1f819191904d5d830483b84ef744390fc23ead457e55"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/AppThreat/ruby_ast_gen/releases/download/v#{version}/ruby_ast_gen-#{version}-linux-gnu-arm64"
      sha256 "53b70f143de1505ddd78f3e658aff6ded6d2c96ded621389775cd1afbd012120"
    end
    on_intel do
      url "https://github.com/AppThreat/ruby_ast_gen/releases/download/v#{version}/ruby_ast_gen-#{version}-linux-gnu-x86_64"
      sha256 "a6dee6bfcd423fdb5f140f77b7ae059a08985a88d8d75c001ee88c9952a5c33c"
    end
  end

  def install
    binary = if OS.mac? && Hardware::CPU.arm?
      "ruby_ast_gen-#{version}-macos-arm64"
    elsif OS.mac?
      "ruby_ast_gen-#{version}-macos-x86_64"
    elsif Hardware::CPU.intel?
      "ruby_ast_gen-#{version}-linux-gnu-x86_64"
    else
      "ruby_ast_gen-#{version}-linux-gnu-arm64"
    end
    bin.install binary => "ruby_ast_gen"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/ruby_ast_gen --version")
  end
end
