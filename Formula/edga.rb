class Edga < Formula
  desc "EDG C/C++ front end that writes a translation unit as JSON"
  homepage "https://github.com/AppThreat/edga"
  version "0.4.2"
  license "Apache-2.0"

  on_macos do
    depends_on macos: :ventura

    on_arm do
      url "https://github.com/AppThreat/edga/releases/download/v#{version}/edga-darwin-arm64"
      sha256 "4704996eef63e8869edd4821e72e80bc4ef8d85f65edc7043cc052580d2f867b"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/AppThreat/edga/releases/download/v#{version}/edga-linux-arm64"
      sha256 "60c874f889520c58d5d6865b395c1cd2e4f5fe289f43f3c6d3c73fb3a3087183"
    end
    on_intel do
      url "https://github.com/AppThreat/edga/releases/download/v#{version}/edga-linux-amd64"
      sha256 "249d2226aa2d88e75a20472b02b1fff39adeadd65d510e6f89f54a5b006f865a"
    end
  end

  def install
    binary = if OS.mac?
      "edga-darwin-arm64"
    elsif Hardware::CPU.intel?
      "edga-linux-amd64"
    else
      "edga-linux-arm64"
    end
    bin.install binary => "edga"
  end

  test do
    system "#{bin}/edga", "--help"
  end
end
