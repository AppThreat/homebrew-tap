class Atom < Formula
  desc "Standalone tool for the atom intermediate representation, powered by chen"
  homepage "https://github.com/AppThreat/atom"
  version "4.0.16"
  license "MIT"

  on_macos do
    depends_on macos: :sequoia

    on_arm do
      url "https://github.com/AppThreat/atom/releases/download/v#{version}/atom-darwin-arm64"
      sha256 "55ebf19ca15b5603c4f4af6aade6a5a56280ae201b943d53a751d155984aa5a1"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/AppThreat/atom/releases/download/v#{version}/atom-arm64"
      sha256 "a2f8182a7f36420b772a5dd893fbf11785a1dcb3bfc7aeb284a68fbaf0224207"
    end
    on_intel do
      url "https://github.com/AppThreat/atom/releases/download/v#{version}/atom-amd64"
      sha256 "9fc4d4ba2dd619a619dace28adce9fd6fda46eac6520e8c77e28dc2dcd84669f"
    end
  end

  def install
    binary = if OS.mac?
      "atom-darwin-arm64"
    elsif Hardware::CPU.intel?
      "atom-amd64"
    else
      "atom-arm64"
    end
    bin.install binary => "atom"
  end

  test do
    system "#{bin}/atom", "--help"
  end
end
