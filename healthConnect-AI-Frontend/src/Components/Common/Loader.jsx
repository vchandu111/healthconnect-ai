import React from "react";
import { DNA } from "react-loader-spinner";

const Loader = ({
  visible = true,
  height = 120,
  width = 120,
  inline = false,
}) => {
  if (inline) {
    return (
      <div className="flex items-center justify-center">
        <DNA
          visible={visible}
          height={height}
          width={width}
          ariaLabel="dna-loading"
          wrapperStyle={{}}
          wrapperClass="dna-wrapper"
        />
      </div>
    );
  }

  return (
    <div
      className="fixed inset-0 flex items-center justify-center bg-white z-50"
      style={{ height: "100vh", width: "100vw" }}
    >
      <DNA
        visible={visible}
        height={height}
        width={width}
        ariaLabel="dna-loading"
        wrapperStyle={{}}
        wrapperClass="dna-wrapper"
      />
    </div>
  );
};

export default Loader;
